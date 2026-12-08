"""Fit and evaluate Milestone 5 experiments.

The fit stage uses training and validation rows only, then freezes a package. The evaluate
stage is the only code here that scores test rows. Finished items are saved at once, so an
interrupted run resumes where it stopped.
"""

import json
import time
import warnings
from dataclasses import dataclass
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.exceptions import ConvergenceWarning

from nids.data.leakage import verify_split
from nids.data.policy import PRIMARY_SCENARIO, ExperimentPolicy
from nids.data.splits import BINARY, MULTICLASS, TEST, TRAIN, VALIDATION
from nids.evaluation.metrics import binary_metrics, multiclass_metrics, pr_auc
from nids.experiments.package import PackageInputs, freeze_package, freeze_path, verify_package
from nids.experiments.plan import Job, calibration_method, expand_jobs, selection_group
from nids.models.data import build_experiment_data
from nids.models.estimators import attack_scores, build_model, fit_details
from nids.models.pipeline import (
    ExperimentData,
    SelectionIntegrityError,
    choose_thresholds,
    evaluate_binary,
    fit_rows,
    save_json,
    targets,
    task_positions,
)
from nids.models.settings import ModelSettings
from nids.reproducibility import build_run_manifest, settings_sha256, write_run_manifest

PORTSCAN_LABELS = ("Portscan", "Infiltration - Portscan")


@dataclass(frozen=True)
class RunFolders:
    root: Path
    models: Path

    def __getattr__(self, name: str) -> Path:
        if name in ("selection", "fitted", "evaluation", "scores", "manifests"):
            return self.root / name
        raise AttributeError(name)

    def create(self) -> None:
        for name in ("selection", "fitted", "evaluation", "scores", "manifests"):
            (self.root / name).mkdir(parents=True, exist_ok=True)
        self.models.mkdir(parents=True, exist_ok=True)


def scenario_data(
    frame: pd.DataFrame,
    policy: ExperimentPolicy,
    settings: ModelSettings,
    seed: int,
    scenario: str,
) -> ExperimentData:
    """Build a scenario's data, and run the hard leakage checks on all its splits."""
    data = build_experiment_data(frame, policy, settings, seed, scenario)
    for split in data.splits.values():
        verify_split(data.frame, split, policy.splits.test_days)
    return data


def fit_pipeline(
    data: ExperimentData,
    settings: ModelSettings,
    job: Job,
    params: dict,
    rows: np.ndarray,
    target: np.ndarray,
):
    """Fit one pipeline, keeping any convergence warning instead of hiding it."""
    model = build_model(
        job.model, job.task, params, settings.model(job.model), job.seed, job.feature_set
    )
    started = time.perf_counter()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", ConvergenceWarning)
        model.fit(data.frame.iloc[rows], target)
    messages = [str(w.message)[:200] for w in caught if w.category is ConvergenceWarning]
    return model, round(time.perf_counter() - started, 1), messages


def convergence_record(model, messages: list[str]) -> dict:
    """Keep a tuning fit's convergence facts, so a rejected candidate is still accounted for."""
    return {**fit_details(model), "warnings": messages}


def window_rows(data: ExperimentData, window: dict) -> tuple[np.ndarray, np.ndarray]:
    """Resolve a selection window into rows, refusing any test day."""
    if "split" in window:
        split = data.splits[window["split"]]
        return fit_rows(data, BINARY, split, TRAIN), fit_rows(data, BINARY, split, VALIDATION)
    day = data.frame["day"].to_numpy()
    train = np.flatnonzero(np.isin(day, window["train_days"]))
    validation = np.flatnonzero(np.isin(day, window["validation_days"]))
    test_days = set(data.frame["day"].iloc[data.splits["friday_holdout"].roles[TEST]])
    if set(day[np.concatenate([train, validation])]) & test_days:
        raise SelectionIntegrityError("A selection window includes a test day.")
    return train, validation


def class_support(data: ExperimentData, train: np.ndarray, validation: np.ndarray) -> dict:
    labels = data.frame["analysis_label"].to_numpy()

    def counts(rows: np.ndarray) -> dict:
        values, totals = np.unique(labels[rows], return_counts=True)
        return {str(v): int(t) for v, t in zip(values, totals, strict=True)}

    return {"train": counts(train), "validation": counts(validation)}


def tune_friday(data: ExperimentData, settings: ModelSettings, model_name: str) -> dict:
    """Score each parameter set on several chronological windows, and keep the best average."""
    seed = settings.run["seeds"][0]
    windows = settings.raw["selection"]["friday"]["windows"]
    target = data.frame["binary_target"].to_numpy()
    job = Job("selection", PRIMARY_SCENARIO, BINARY, "friday", model_name, data.feature_set, seed)
    trials, support = [], {}
    for params in settings.parameter_grid(model_name):
        scores, convergence = {}, {}
        for window in windows:
            train, validation = window_rows(data, window)
            support[window["name"]] = class_support(data, train, validation)
            if target[train].max() == 0:
                scores[window["name"]] = None
                continue
            model, _, messages = fit_pipeline(data, settings, job, params, train, target[train])
            convergence[window["name"]] = convergence_record(model, messages)
            values = attack_scores(model, data.frame.iloc[validation])
            scores[window["name"]] = pr_auc(target[validation], values)
        known = [value for value in scores.values() if value is not None]
        trials.append(
            {
                "params": params,
                "window_scores": scores,
                "validation_score": float(np.mean(known)),
                "convergence": convergence,
            }
        )
        print(f"  {model_name} {params}: {scores}", flush=True)
    best = max(trials, key=lambda trial: trial["validation_score"])
    winners = {
        window["name"]: max(trials, key=lambda t: t["window_scores"][window["name"]] or 0)["params"]
        for window in windows
    }
    agreement = sum(params == best["params"] for params in winners.values())
    return {
        "group": "friday",
        "model": model_name,
        "selection_metric": "mean PR-AUC across chronological windows",
        "chosen_params": best["params"],
        "trials": trials,
        "windows_agreeing_with_choice": agreement,
        "window_count": len(windows),
        "class_support": support,
    }


def tune_single(
    data: ExperimentData, settings: ModelSettings, task: str, split_name: str, model_name: str
) -> dict:
    """Score each parameter set on one split's validation rows."""
    split = data.splits[split_name]
    seed = settings.run["seeds"][0]
    train = fit_rows(data, task, split, TRAIN)
    validation = fit_rows(data, task, split, VALIDATION)
    job = Job("selection", PRIMARY_SCENARIO, task, split_name, model_name, data.feature_set, seed)
    trials = []
    for params in settings.parameter_grid(model_name):
        model, _, messages = fit_pipeline(
            data, settings, job, params, train, targets(data, task, train)
        )
        features = data.frame.iloc[validation]
        target = targets(data, task, validation)
        if task == BINARY:
            score = pr_auc(target, attack_scores(model, features)) or 0.0
        else:
            classes = list(data.multiclass_plans[split_name].included)
            score = multiclass_metrics(target, model.predict(features), classes, 0)["macro_f1"]
        trials.append(
            {
                "params": params,
                "validation_score": score,
                "convergence": convergence_record(model, messages),
            }
        )
        print(f"  {task} {split_name} {model_name} {params}: {score:.4f}", flush=True)
    best = max(trials, key=lambda trial: trial["validation_score"])
    return {
        "group": split_name,
        "model": model_name,
        "selection_metric": "pr_auc" if task == BINARY else "macro_f1",
        "chosen_params": best["params"],
        "trials": trials,
    }


def selection_path(folders: RunFolders, task: str, group: str, model: str) -> Path:
    return folders.selection / f"{task}__{group}__{model}.json"


def run_selection(
    data: ExperimentData, settings: ModelSettings, folders: RunFolders, jobs: list[Job]
) -> None:
    needed = {(j.task, selection_group(j.split, settings), j.model) for j in jobs}
    for task, group, model in sorted(needed):
        path = selection_path(folders, task, group, model)
        if path.exists():
            continue
        print(f"Selecting {task} {group} {model}", flush=True)
        if group == "friday":
            result = tune_friday(data, settings, model)
        else:
            result = tune_single(data, settings, task, group, model)
        save_json(result, path)


def audit_tuning_convergence(
    data: ExperimentData, settings: ModelSettings, folders: RunFolders, model: str
) -> dict:
    """Repeat one model's tuning to recover convergence facts the first run did not save.

    The frozen selection records are only read. Tuning uses no test rows, and the repeat also
    shows whether the original choices reproduce.
    """
    results = {}
    for path in sorted(folders.selection.glob(f"*__{model}.json")):
        frozen = json.loads(path.read_text(encoding="utf-8"))
        task, group = path.stem.split("__")[:2]
        if group == "friday":
            repeat = tune_friday(data, settings, model)
        else:
            repeat = tune_single(data, settings, task, group, model)
        results[path.stem] = {
            "same_choice_as_frozen_record": repeat["chosen_params"] == frozen["chosen_params"],
            "largest_score_difference": max(
                abs(new["validation_score"] - old["validation_score"])
                for new, old in zip(repeat["trials"], frozen["trials"], strict=True)
            ),
            "trials": repeat["trials"],
        }
    save_json(results, folders.root / "tuning_convergence.json")
    return results


def write_manifest(
    config, folders: RunFolders, policy_raw: dict, settings: ModelSettings, job: Job, params: dict
) -> None:
    path = folders.manifests / f"{job.key}.json"
    if path.exists():
        return
    manifest = build_run_manifest(
        job.seed,
        config.source_path,
        dataset=config.dataset,
        preprocessing=policy_raw,
        split_strategy=job.split,
        model_config={
            "model": job.model,
            "task": job.task,
            "experiment": job.experiment,
            "scenario": job.scenario,
            "params": params,
            "settings_sha256": settings_sha256(settings.raw),
        },
        feature_schema_version=job.feature_set,
    )
    write_run_manifest(manifest, path)


def fit_job(
    data: ExperimentData, settings: ModelSettings, folders: RunFolders, job: Job, params: dict
) -> None:
    record_path = folders.fitted / f"{job.key}.json"
    if record_path.exists():
        return
    split = data.splits[job.split]
    rows = fit_rows(data, job.task, split, TRAIN)
    model, seconds, messages = fit_pipeline(
        data, settings, job, params, rows, targets(data, job.task, rows)
    )
    thresholds = choose_thresholds(data, settings, split, model) if job.task == BINARY else None
    joblib.dump(model, folders.models / f"{job.key}.joblib", compress=3)
    save_json(
        {
            "job": job.__dict__,
            "params": params,
            "fit_rows": len(rows),
            "fit_seconds": seconds,
            "fit_details": fit_details(model),
            "convergence_warnings": messages,
            "calibration_method": calibration_method(job.split, settings),
            "thresholds": thresholds,
        },
        record_path,
    )
    print(f"  fitted {job.key} in {seconds}s", flush=True)


def run_fit_stage(
    frame: pd.DataFrame,
    policy: ExperimentPolicy,
    settings: ModelSettings,
    folders: RunFolders,
    config,
    inputs: PackageInputs,
) -> None:
    """Select, fit and calibrate on training and validation rows, then freeze the package."""
    folders.create()
    if freeze_path(folders.root).exists():
        raise SelectionIntegrityError("The package is already frozen. Use a new run folder.")

    data = scenario_data(frame, policy, settings, config.seed, PRIMARY_SCENARIO)
    jobs = expand_jobs(settings, list(data.splits))
    run_selection(data, settings, folders, jobs)
    for scenario in dict.fromkeys(job.scenario for job in jobs):
        if scenario != PRIMARY_SCENARIO:
            data = scenario_data(frame, policy, settings, config.seed, scenario)
        for job in (j for j in jobs if j.scenario == scenario):
            group = selection_group(job.split, settings)
            selection = selection_path(folders, job.task, group, job.model)
            params = json.loads(selection.read_text(encoding="utf-8"))["chosen_params"]
            fit_job(data, settings, folders, job, params)
            write_manifest(config, folders, policy.raw, settings, job, params)
    freeze_package(inputs, folders.root, folders.models)


def label_against_benign(
    labels: np.ndarray,
    target: np.ndarray,
    flagged: np.ndarray,
    attack_labels: tuple[str, ...],
    base_rates: list[float],
) -> dict:
    """Score specific attack labels against benign flows, leaving other attacks out."""
    result = {}
    benign = target == 0
    for label in attack_labels:
        chosen = labels == label
        if chosen.any():
            rows = chosen | benign
            result[label] = binary_metrics(target[rows], flagged[rows], base_rates)
    return result


def evaluate_job(
    data: ExperimentData, settings: ModelSettings, folders: RunFolders, job: Job
) -> None:
    output = folders.evaluation / f"{job.key}.json"
    if output.exists():
        return
    record = json.loads((folders.fitted / f"{job.key}.json").read_text(encoding="utf-8"))
    model = joblib.load(folders.models / f"{job.key}.joblib")
    split = data.splits[job.split]
    rows = task_positions(data, job.task, split, TEST)
    features = data.frame.iloc[rows]
    if job.task == MULTICLASS:
        plan = data.multiclass_plans[job.split]
        results = multiclass_metrics(
            targets(data, MULTICLASS, rows),
            model.predict(features),
            list(plan.included),
            data.low_confidence_flows,
        )
        results["excluded_classes"] = plan.excluded
    else:
        scores = attack_scores(model, features)
        np.save(folders.scores / f"{job.key}.npy", scores.astype("float32"))
        results = evaluate_binary(data, settings, split, record, scores, rows, split.roles[TRAIN])
        labels = data.frame["analysis_label"].to_numpy()[rows]
        target = data.frame["binary_target"].to_numpy()[rows]
        for name, item in record["thresholds"].items():
            results["operating_points"][name]["portscan_against_benign"] = label_against_benign(
                labels, target, scores > item["threshold"], PORTSCAN_LABELS, []
            )
    results["job"] = job.__dict__
    results["calibration_method"] = record["calibration_method"]
    save_json(results, output)
    print(f"  evaluated {job.key}", flush=True)


def run_evaluate_stage(
    frame: pd.DataFrame,
    policy: ExperimentPolicy,
    settings: ModelSettings,
    folders: RunFolders,
    config,
    inputs: PackageInputs,
) -> dict:
    """Verify the package, score test rows once, and verify the package again."""
    before = verify_package(inputs, folders.root, folders.models)
    data = scenario_data(frame, policy, settings, config.seed, PRIMARY_SCENARIO)
    jobs = expand_jobs(settings, list(data.splits))
    for scenario in dict.fromkeys(job.scenario for job in jobs):
        if scenario != PRIMARY_SCENARIO:
            data = scenario_data(frame, policy, settings, config.seed, scenario)
        for job in (j for j in jobs if j.scenario == scenario):
            evaluate_job(data, settings, folders, job)
    after = verify_package(inputs, folders.root, folders.models)
    result = {"package_sha256_before": before, "package_sha256_after": after}
    save_json(result, folders.root / "package_verification.json")
    return result
