"""Two-stage experiment pipeline.

The fit stage sees training and validation rows only. It picks parameters and thresholds,
then freezes them by hash. The evaluate stage is the only code that touches test rows, and it
refuses to run unless the frozen selections are intact.

Each finished item is saved at once, so an interrupted run resumes where it stopped.
"""

import hashlib
import json
import time
from dataclasses import dataclass
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from nids.config import Config
from nids.data.leakage import evaluation_subsets
from nids.data.splits import BINARY, MULTICLASS, REFIT_TRAIN, TEST, TRAIN, VALIDATION, Split
from nids.data.tasks import MulticlassPlan, multiclass_positions
from nids.evaluation.metrics import (
    binary_metrics,
    multiclass_metrics,
    per_label_detection,
    pr_auc,
    threshold_for_best_f1,
    threshold_for_fpr,
)
from nids.models.estimators import attack_scores, build_model, fit_details
from nids.models.settings import (
    REFIT_VARIANT,
    TRAIN_VARIANT,
    Experiment,
    ModelSettings,
    planned_experiments,
    planned_tuning,
)
from nids.reproducibility import build_run_manifest, settings_sha256, write_run_manifest


class SelectionIntegrityError(RuntimeError):
    """Raised when frozen selections are missing or were changed after freezing."""


@dataclass(frozen=True)
class ExperimentData:
    frame: pd.DataFrame
    splits: dict[str, Split]
    multiclass_plans: dict[str, MulticlassPlan]
    hashes: object
    feature_set: str
    low_confidence_flows: int


@dataclass(frozen=True)
class RunPaths:
    root: Path
    models: Path

    @property
    def selection(self) -> Path:
        return self.root / "selection"

    @property
    def fitted(self) -> Path:
        return self.root / "fitted"

    @property
    def evaluation(self) -> Path:
        return self.root / "evaluation"

    @property
    def scores(self) -> Path:
        return self.root / "scores"

    @property
    def manifests(self) -> Path:
        return self.root / "manifests"

    @property
    def freeze_file(self) -> Path:
        return self.root / "selection_freeze.json"

    def create(self) -> None:
        for path in (
            self.selection,
            self.fitted,
            self.evaluation,
            self.scores,
            self.manifests,
            self.models,
        ):
            path.mkdir(parents=True, exist_ok=True)


def save_json(data: dict, path: Path) -> None:
    """Write through a temporary file, so an interrupted write cannot leave a broken result."""
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, indent=2, default=to_plain), encoding="utf-8")
    temporary.replace(path)


def to_plain(value: object) -> object:
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError(f"Cannot save value of type {type(value).__name__}")


def task_positions(data: ExperimentData, task: str, split: Split, role: str) -> np.ndarray:
    positions = split.roles[role]
    if task == MULTICLASS:
        return multiclass_positions(data.frame, positions, data.multiclass_plans[split.name])
    return positions


def targets(data: ExperimentData, task: str, positions: np.ndarray) -> np.ndarray:
    column = "binary_target" if task == BINARY else "analysis_label"
    return data.frame[column].to_numpy()[positions]


def fit_rows(data: ExperimentData, task: str, split: Split, role: str) -> np.ndarray:
    """Return rows for fitting. This is the single gate that keeps test rows out of fitting."""
    if role == TEST:
        raise SelectionIntegrityError("Test rows must never be used for fitting or selection.")
    return task_positions(data, task, split, role)


def fit_model(
    data: ExperimentData,
    settings: ModelSettings,
    experiment: Experiment,
    params: dict,
    role: str,
):
    split = data.splits[experiment.split]
    rows = fit_rows(data, experiment.task, split, role)
    model = build_model(
        experiment.model,
        experiment.task,
        params,
        settings.model(experiment.model),
        experiment.seed,
        data.feature_set,
    )
    started = time.perf_counter()
    model.fit(data.frame.iloc[rows], targets(data, experiment.task, rows))
    return model, round(time.perf_counter() - started, 1)


def validation_score(
    data: ExperimentData, task: str, split: Split, model, classes: list[str] | None = None
) -> float:
    """Score on validation rows: PR-AUC for binary, macro F1 for multiclass."""
    rows = fit_rows(data, task, split, VALIDATION)
    features = data.frame.iloc[rows]
    target = targets(data, task, rows)
    if task == BINARY:
        score = pr_auc(target, attack_scores(model, features))
        return 0.0 if score is None else score
    return multiclass_metrics(target, model.predict(features), classes, 0)["macro_f1"]


def tune(
    data: ExperimentData, settings: ModelSettings, task: str, split_name: str, model_name: str
) -> dict:
    """Try each parameter combination, and keep the best validation score."""
    split = data.splits[split_name]
    seed = settings.run["seeds"][0]
    classes = None
    if task == MULTICLASS:
        classes = list(data.multiclass_plans[split_name].included)
    trials = []
    for params in settings.parameter_grid(model_name):
        experiment = Experiment(task, split_name, model_name, seed)
        model, seconds = fit_model(data, settings, experiment, params, TRAIN)
        score = validation_score(data, task, split, model, classes)
        trials.append({"params": params, "validation_score": score, "fit_seconds": seconds})
        print(f"  tuned {model_name} {params}: {score:.4f} in {seconds}s", flush=True)
    best = max(trials, key=lambda trial: trial["validation_score"])
    return {
        "task": task,
        "split": split_name,
        "model": model_name,
        "selection_metric": "pr_auc" if task == BINARY else "macro_f1",
        "chosen_params": best["params"],
        "trials": trials,
    }


def choose_thresholds(data: ExperimentData, settings: ModelSettings, split: Split, model) -> dict:
    """Set every operating point from validation rows only."""
    rows = fit_rows(data, BINARY, split, VALIDATION)
    target = targets(data, BINARY, rows)
    scores = attack_scores(model, data.frame.iloc[rows])
    benign = scores[target == 0]
    thresholds = {}
    for budget in settings.run["fpr_budgets"]:
        value = threshold_for_fpr(benign, budget)
        thresholds[f"fpr_{budget}"] = {
            "threshold": value,
            "validation_fpr": float((benign > value).mean()),
            "validation_recall": float((scores[target == 1] > value).mean()),
        }
    value = threshold_for_best_f1(target, scores)
    thresholds["best_f1"] = {
        "threshold": value,
        "validation_fpr": float((benign > value).mean()),
        "validation_recall": float((scores[target == 1] > value).mean()),
    }
    return thresholds


def write_manifest(
    config: Config,
    paths: RunPaths,
    policy_raw: dict,
    settings: ModelSettings,
    experiment: Experiment,
    params: dict,
    feature_schema: str,
) -> None:
    path = paths.manifests / f"{experiment.key}.json"
    if path.exists():
        return
    manifest = build_run_manifest(
        experiment.seed,
        config.source_path,
        dataset=config.dataset,
        preprocessing=policy_raw,
        split_strategy=experiment.split,
        model_config={
            "model": experiment.model,
            "task": experiment.task,
            "variant": experiment.variant,
            "params": params,
            "settings_sha256": settings_sha256(settings.raw),
        },
        feature_schema_version=feature_schema,
    )
    write_run_manifest(manifest, path)


def parameters_for(paths: RunPaths, settings: ModelSettings, experiment: Experiment) -> dict:
    """Read chosen parameters. Gap sensitivity reuses parameters chosen on the main split."""
    gap = settings.gap_sensitivity
    source = experiment.selection_key
    if experiment.split in gap["splits"]:
        source = f"{experiment.task}__{gap['parameters_from']}__{experiment.model}"
    selection = json.loads((paths.selection / f"{source}.json").read_text(encoding="utf-8"))
    return selection["chosen_params"]


def fit_one(
    data: ExperimentData,
    settings: ModelSettings,
    paths: RunPaths,
    experiment: Experiment,
    params: dict,
    role: str,
    thresholds: dict | None,
) -> dict:
    record_path = paths.fitted / f"{experiment.key}.json"
    if record_path.exists():
        return json.loads(record_path.read_text(encoding="utf-8"))

    model, seconds = fit_model(data, settings, experiment, params, role)
    split = data.splits[experiment.split]
    if experiment.task == BINARY and thresholds is None:
        thresholds = choose_thresholds(data, settings, split, model)
    joblib.dump(model, paths.models / f"{experiment.key}.joblib", compress=3)
    record = {
        "experiment": experiment.__dict__,
        "params": params,
        "fit_role": role,
        "fit_rows": len(fit_rows(data, experiment.task, split, role)),
        "fit_seconds": seconds,
        "fit_details": fit_details(model),
        "thresholds": thresholds,
    }
    save_json(record, record_path)
    print(f"  fitted {experiment.key} in {seconds}s", flush=True)
    return record


def run_fit_stage(
    data: ExperimentData,
    settings: ModelSettings,
    paths: RunPaths,
    config: Config,
    policy_raw: dict,
    feature_schema: str,
) -> None:
    """Tune, fit and set thresholds using training and validation rows, then freeze."""
    paths.create()
    if paths.freeze_file.exists():
        raise SelectionIntegrityError("Selections are already frozen. Use a new run folder.")

    for task, split_name, model_name in planned_tuning(settings):
        path = paths.selection / f"{task}__{split_name}__{model_name}.json"
        if not path.exists():
            print(f"Tuning {task} {split_name} {model_name}", flush=True)
            save_json(tune(data, settings, task, split_name, model_name), path)

    for experiment in planned_experiments(settings):
        params = parameters_for(paths, settings, experiment)
        record = fit_one(data, settings, paths, experiment, params, TRAIN, None)
        write_manifest(config, paths, policy_raw, settings, experiment, params, feature_schema)
        split = data.splits[experiment.split]
        if REFIT_TRAIN in split.roles:
            refit = Experiment(
                experiment.task, experiment.split, experiment.model, experiment.seed, REFIT_VARIANT
            )
            fit_one(data, settings, paths, refit, params, REFIT_TRAIN, record["thresholds"])
            write_manifest(config, paths, policy_raw, settings, refit, params, feature_schema)

    freeze_selections(paths)


def selection_hashes(paths: RunPaths) -> dict[str, str]:
    hashes = {}
    for folder in (paths.selection, paths.fitted):
        for path in sorted(folder.glob("*.json")):
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            hashes[f"{folder.name}/{path.name}"] = digest
    return hashes


def freeze_selections(paths: RunPaths) -> None:
    save_json({"files": selection_hashes(paths)}, paths.freeze_file)


def verify_frozen_selections(paths: RunPaths) -> None:
    if not paths.freeze_file.exists():
        raise SelectionIntegrityError("Run the fit stage first: selections are not frozen.")
    frozen = json.loads(paths.freeze_file.read_text(encoding="utf-8"))["files"]
    if frozen != selection_hashes(paths):
        raise SelectionIntegrityError("Selections changed after they were frozen.")


def false_positive_breakdown(frame: pd.DataFrame, rows: np.ndarray, flagged: np.ndarray) -> dict:
    """Describe which benign flows were flagged."""
    selected = frame.iloc[rows]
    benign = (selected["binary_target"] == 0).to_numpy()
    alerts = selected[benign & flagged]
    attempted = selected["attempted"].to_numpy()
    reverse = selected["reverse_scan_flow"].to_numpy()
    true_benign = benign & ~attempted

    def share(group: np.ndarray) -> dict:
        total = int(group.sum())
        hits = int((group & flagged).sum())
        return {"flows": total, "flagged": hits, "share": hits / total if total else None}

    return {
        "true_benign": share(true_benign),
        "attempted_relabelled_benign": share(benign & attempted),
        "reverse_scan_flows": share(benign & reverse),
        "by_protocol": {int(k): int(v) for k, v in alerts["Protocol"].value_counts().items()},
        "top_destination_ports": {
            int(k): int(v) for k, v in alerts["Dst Port"].value_counts().head(10).items()
        },
    }


def evaluate_binary(
    data: ExperimentData,
    settings: ModelSettings,
    split: Split,
    record: dict,
    scores: np.ndarray,
    rows: np.ndarray,
    train_rows: np.ndarray,
) -> dict:
    frame = data.frame
    base_rates = settings.run["base_rates"]
    subsets = evaluation_subsets(frame, data.hashes, train_rows, rows)
    position_of = np.full(len(frame), -1, dtype=np.int64)
    position_of[rows] = np.arange(len(rows))
    target_all = frame["binary_target"].to_numpy()
    labels_all = frame["analysis_label"].to_numpy()

    points = {}
    for name, item in record["thresholds"].items():
        flagged = scores > item["threshold"]
        populations = {}
        for subset_name, subset_rows in subsets.items():
            if len(subset_rows) == 0:
                populations[subset_name] = None
                continue
            indices = position_of[subset_rows]
            populations[subset_name] = binary_metrics(
                target_all[subset_rows], flagged[indices], base_rates
            )
        points[name] = {
            "threshold": item["threshold"],
            "validation_fpr": item["validation_fpr"],
            "populations": populations,
            "per_label": per_label_detection(labels_all[rows], flagged, data.low_confidence_flows),
            "per_label_unseen_pattern": per_label_detection(
                labels_all[subsets["unseen_pattern"]],
                flagged[position_of[subsets["unseen_pattern"]]],
                data.low_confidence_flows,
            ),
            "false_positives": false_positive_breakdown(frame, rows, flagged),
        }
    return {
        "pr_auc": {
            name: pr_auc(target_all[subset_rows], scores[position_of[subset_rows]])
            if len(subset_rows)
            else None
            for name, subset_rows in subsets.items()
        },
        "test_rows": len(rows),
        "subset_rows": {name: len(subset_rows) for name, subset_rows in subsets.items()},
        "operating_points": points,
    }


def evaluate_one(
    data: ExperimentData, settings: ModelSettings, paths: RunPaths, experiment: Experiment
) -> None:
    output = paths.evaluation / f"{experiment.key}.json"
    if output.exists():
        return
    record = json.loads((paths.fitted / f"{experiment.key}.json").read_text(encoding="utf-8"))
    model = joblib.load(paths.models / f"{experiment.key}.joblib")
    split = data.splits[experiment.split]
    rows = task_positions(data, experiment.task, split, TEST)
    features = data.frame.iloc[rows]

    started = time.perf_counter()
    if experiment.task == BINARY:
        scores = attack_scores(model, features)
        np.save(paths.scores / f"{experiment.key}.npy", scores.astype("float32"))
        train_role = REFIT_TRAIN if experiment.variant == REFIT_VARIANT else TRAIN
        results = evaluate_binary(
            data, settings, split, record, scores, rows, split.roles[train_role]
        )
    else:
        plan = data.multiclass_plans[experiment.split]
        results = multiclass_metrics(
            targets(data, MULTICLASS, rows),
            model.predict(features),
            list(plan.included),
            data.low_confidence_flows,
        )
        results["excluded_classes"] = plan.excluded
    results["experiment"] = experiment.__dict__
    results["scoring_seconds"] = round(time.perf_counter() - started, 1)
    save_json(results, output)
    print(f"  evaluated {experiment.key}", flush=True)


def all_experiments(data: ExperimentData, settings: ModelSettings) -> list[Experiment]:
    """List every saved model, including refits."""
    experiments = []
    for experiment in planned_experiments(settings):
        experiments.append(experiment)
        if REFIT_TRAIN in data.splits[experiment.split].roles:
            experiments.append(
                Experiment(
                    experiment.task,
                    experiment.split,
                    experiment.model,
                    experiment.seed,
                    REFIT_VARIANT,
                )
            )
    return experiments


def run_evaluate_stage(data: ExperimentData, settings: ModelSettings, paths: RunPaths) -> None:
    """Score test rows once, using frozen selections only."""
    verify_frozen_selections(paths)
    for experiment in all_experiments(data, settings):
        evaluate_one(data, settings, paths, experiment)
    verify_frozen_selections(paths)


def default_paths(config: Config, run_name: str) -> RunPaths:
    return RunPaths(config.paths.results / run_name, config.paths.models / run_name)


__all__ = [
    "ExperimentData",
    "RunPaths",
    "SelectionIntegrityError",
    "TRAIN_VARIANT",
    "default_paths",
    "run_evaluate_stage",
    "run_fit_stage",
]
