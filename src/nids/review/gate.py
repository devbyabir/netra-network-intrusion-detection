"""The second reproducibility gate, run from scratch after the first failed.

The first gate's record is kept unchanged, and its hash is stored here. This gate is stricter:
every Logistic Regression job in all scenarios takes part, row-order and batch checks run on every
job at every thread setting, and tolerances are fixed in the config before any run.

Run with: python -m nids.review.gate --threads 4 --output path.json
"""

import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression

from nids.config import load_config
from nids.data.loading import load_all_days
from nids.data.policy import load_policy
from nids.data.splits import MULTICLASS, TEST, VALIDATION
from nids.experiments.run import RUN_NAME, SETTINGS_PATH
from nids.experiments.runner import RunFolders, scenario_data
from nids.models.pipeline import task_positions
from nids.models.scoring import (
    deterministic_scores,
    fixed_order_linear_decision,
    fixed_order_linear_scores,
    linear_input,
    scoring_method_name,
)
from nids.models.settings import load_settings
from nids.reproducibility import file_sha256
from nids.review.common import (
    PROJECT_ROOT,
    array_sha256,
    job_of,
    job_rows,
    load_frozen_model,
    load_review_config,
    read_json,
    write_json,
)
from nids.review.rescore import SCENARIOS
from nids.review.ties import (
    ALL_THREADS,
    methods_for,
    score_once,
    summarize_method,
    worker_environment,
)

LINEAR = "logistic_regression"
FIRST_GATE_RECORD = "tie_investigation.json"


def gate_jobs(folders: RunFolders, gate: dict) -> dict[str, list[str]]:
    """List jobs by scenario: every Logistic Regression job, plus the other models' test jobs."""
    keys = {path.stem for path in folders.evaluation.glob(f"*{LINEAR}*.json")}
    for family, names in gate["jobs"].items():
        if family != LINEAR:
            keys.update(names)
    by_scenario: dict[str, list[str]] = {scenario: [] for scenario in SCENARIOS}
    for key in sorted(keys):
        by_scenario[job_of(folders, key)["scenario"]].append(key)
    return by_scenario


def linear_structure(model, frame, feature_set_size: int) -> dict:
    """Check the facts the fixed-order sum relies on."""
    estimator = model.named_steps["model"]
    transformed = model[:-1].transform(frame)
    coefficients = np.atleast_2d(estimator.coef_)
    binary = len(estimator.classes_) == 2
    names_in = list(estimator.feature_names_in_)
    names_out = list(model[:-1].get_feature_names_out())
    zero_rows = np.zeros((2, coefficients.shape[1]))
    at_zero = np.atleast_2d(fixed_order_linear_decision(estimator, zero_rows).T).T
    return {
        "feature_order_matches_fit": list(transformed.columns) == names_in == names_out,
        "coefficient_count_matches_features": coefficients.shape[1] == len(names_in),
        "coefficient_rows_match_task": coefficients.shape[0]
        == (1 if binary else len(estimator.classes_)),
        "intercept_count_matches_rows": estimator.intercept_.shape == (coefficients.shape[0],),
        "intercept_applied_once": bool(np.array_equal(at_zero[0], estimator.intercept_)),
        "attack_is_positive_class": (not binary) or list(estimator.classes_) == [0, 1],
        "input_is_float64": bool((transformed.dtypes == np.float64).all()),
        "coefficients_are_float64": coefficients.dtype == np.float64,
        "intercept_is_float64": estimator.intercept_.dtype == np.float64,
        "scores_are_float64": fixed_order_linear_scores(model, frame.iloc[:2]).dtype == np.float64
        if binary
        else True,
        "feature_columns_counted": int(len(names_in)),
        "feature_set_columns": feature_set_size,
    }


def agreement_with_library(model, frame, tolerances: dict) -> dict:
    """Compare with scikit-learn's own decision scores, within tolerances fixed in advance."""
    estimator = model.named_steps["model"]
    values = linear_input(model, frame)
    ours = fixed_order_linear_decision(estimator, values)
    library = estimator.decision_function(model[:-1].transform(frame))
    allowed = tolerances["decision_relative"] * np.maximum(1.0, np.abs(library))
    excess = float((np.abs(ours - library) / allowed).max())
    result = {
        "largest_decision_difference": float(np.abs(ours - library).max()),
        "largest_decision_magnitude": float(np.abs(library).max()),
        "decision_within_tolerance": excess <= 1.0,
    }
    if len(estimator.classes_) == 2:
        difference = np.abs(
            fixed_order_linear_scores(model, frame) - model.predict_proba(frame)[:, 1]
        )
        result["largest_probability_difference"] = float(difference.max())
        result["probability_within_tolerance"] = (
            float(difference.max()) <= tolerances["probability"]
        )
    else:
        chosen = estimator.classes_[np.argmax(ours, axis=1)]
        result["labels_differing_from_library"] = int((chosen != model.predict(frame)).sum())
    return result


def multiclass_run(model, frame) -> dict:
    decision = fixed_order_linear_decision(model.named_steps["model"], linear_input(model, frame))
    return {"decision_sha256": array_sha256(decision)}


def order_and_batches(score, frame, rows, gate: dict) -> dict:
    """Check that a flow's score does not depend on its position or batch."""
    reference = score(frame.iloc[rows])
    order = np.random.default_rng(gate["shuffle_seed"]).permutation(len(rows))
    restored = np.empty_like(reference)
    restored[order] = score(frame.iloc[rows[order]])
    results = {"same_after_shuffling": bool(np.array_equal(reference, restored))}
    for size in gate["batch_rows"]:
        parts = [score(frame.iloc[rows[i : i + size]]) for i in range(0, len(rows), size)]
        results[f"same_in_batches_of_{size}"] = bool(
            np.array_equal(reference, np.concatenate(parts))
        )
    return results


def run_multiclass_job(data, folders, key, job, gate: dict, tolerances: dict) -> dict:
    split = data.splits[job["split"]]
    frame = data.frame
    rows = task_positions(data, MULTICLASS, split, TEST)
    calibration = task_positions(data, MULTICLASS, split, VALIDATION)
    model = load_frozen_model(folders, key)

    def score(selected):
        return fixed_order_linear_decision(
            model.named_steps["model"], linear_input(model, selected)
        )

    return {
        "model_type": LINEAR,
        "task": job["task"],
        "scoring_method": "fixed_order_linear",
        "runs": [
            {
                "test_sha256": multiclass_run(model, frame.iloc[rows])["decision_sha256"],
                "calibration_sha256": multiclass_run(model, frame.iloc[calibration])[
                    "decision_sha256"
                ],
            }
            for _ in range(gate["repeats"])
        ],
        "invariance": order_and_batches(score, frame, rows, gate),
        "structure": linear_structure(model, frame.iloc[rows], 0),
        "agreement": agreement_with_library(model, frame.iloc[rows], tolerances),
    }


def run_binary_job(data, folders, key, job, threads, gate, budgets, tolerances) -> dict:
    workers = ALL_THREADS if threads == 0 else threads
    rows = job_rows(data, job["split"])
    frame = data.frame
    model = load_frozen_model(folders, key)
    entry = {
        "model_type": job["model"],
        "task": job["task"],
        "scoring_method": scoring_method_name(model),
        "methods": {},
    }
    for name, method in methods_for(model, threads).items():
        entry["methods"][name] = [
            score_once(method, load_frozen_model(folders, key), frame, rows, budgets)
            for _ in range(gate["repeats"])
        ]

    def score(selected):
        return deterministic_scores(load_frozen_model(folders, key), selected, workers)

    entry["invariance"] = order_and_batches(score, frame, rows.test, gate)
    if isinstance(model.named_steps["model"], LogisticRegression):
        entry["structure"] = linear_structure(model, frame.iloc[rows.test], 0)
        entry["agreement"] = agreement_with_library(model, frame.iloc[rows.test], tolerances)
    return entry


def run_worker(threads: int, output: Path) -> None:
    config = load_config()
    review = load_review_config()
    gate, tolerances = review["gate"], review["tolerances"]
    settings = load_settings(SETTINGS_PATH)
    budgets = settings.run["fpr_budgets"]
    folders = RunFolders(config.paths.results / RUN_NAME, config.paths.models / RUN_NAME)
    frame = load_all_days(config.paths.data_raw / config.dataset.extract_dir)
    policy = load_policy()
    results = {"threads": threads, "jobs": {}}
    for scenario, keys in gate_jobs(folders, gate).items():
        if not keys:
            continue
        data = scenario_data(frame, policy, settings, config.seed, scenario)
        for key in keys:
            job = job_of(folders, key)
            if job["task"] == MULTICLASS:
                entry = run_multiclass_job(data, folders, key, job, gate, tolerances)
            else:
                entry = run_binary_job(data, folders, key, job, threads, gate, budgets, tolerances)
            results["jobs"][key] = entry
            print(f"  threads={threads} {key}", flush=True)
    write_json(results, output)


def chosen_method(entry: dict) -> str:
    """Name the method v2 will use for this job."""
    return "fixed_order" if entry["model_type"] == "random_forest" else "deterministic"


def chosen_runs(entry: dict) -> list[dict]:
    return entry["runs"] if "runs" in entry else entry["methods"][chosen_method(entry)]


def job_failures(entries: dict[int, dict]) -> list[str]:
    """List every required condition a job failed, across all thread settings."""
    failures = []
    runs = [run for entry in entries.values() for run in chosen_runs(entry)]
    for field in ("calibration_sha256", "test_sha256", "thresholds_hex"):
        if len({str(run.get(field)) for run in runs}) != 1:
            failures.append(f"different {field}")
    for threads, entry in entries.items():
        for name, value in entry["invariance"].items():
            if not value:
                failures.append(f"threads={threads}: {name} failed")
        for name, value in entry.get("structure", {}).items():
            if value is False:
                failures.append(f"threads={threads}: {name} failed")
        agreement = entry.get("agreement", {})
        for name, value in agreement.items():
            if name.endswith("within_tolerance") and not value:
                failures.append(f"threads={threads}: {name} failed")
        if agreement.get("labels_differing_from_library"):
            failures.append(f"threads={threads}: labels differ from library")
        methods = entry.get("methods", {})
        if "library_single_thread" in methods:
            ours = [run["test_sha256"] for run in methods["fixed_order"]]
            theirs = [run["test_sha256"] for run in methods["library_single_thread"]]
            if set(ours) != set(theirs):
                failures.append("fixed tree order differs from library single-thread scores")
    return failures


def evaluate_gate(workers: list[dict], required_settings: list[int]) -> dict:
    """Pass only if every job meets every condition at every required thread setting."""
    settings = sorted(worker["threads"] for worker in workers)
    keys = sorted({key for worker in workers for key in worker["jobs"]})
    failures = {}
    jobs = {}
    for key in keys:
        entries = {w["threads"]: w["jobs"][key] for w in workers if key in w["jobs"]}
        problems = job_failures(entries)
        if sorted(entries) != sorted(required_settings):
            problems.append("missing a required thread setting")
        if problems:
            failures[key] = problems
        first = next(iter(entries.values()))
        jobs[key] = {
            "model_type": first["model_type"],
            "task": first["task"],
            "scoring_method": first["scoring_method"],
            "runs_compared": sum(len(chosen_runs(entry)) for entry in entries.values()),
            "summary": summarize_method(chosen_runs(first))
            if "methods" in first
            else {"repeats": len(first["runs"])},
            "by_thread_setting": {
                str(threads): {
                    name: summarize_method(runs) for name, runs in entry.get("methods", {}).items()
                }
                for threads, entry in entries.items()
            },
            "invariance": {str(t): e["invariance"] for t, e in entries.items()},
            "structure": first.get("structure"),
            "agreement": {str(t): e["agreement"] for t, e in entries.items() if "agreement" in e},
        }
    passed = not failures and settings == sorted(required_settings) and bool(jobs)
    return {
        "gate_passed": passed,
        "thread_settings": settings,
        "jobs_tested": len(jobs),
        "failures": failures,
        "jobs": jobs,
    }


def run_gate(review: Path) -> dict:
    """Run every thread setting from scratch, then judge the results."""
    folder = review / "gate2_runs"
    settings = load_review_config()["gate"]["thread_counts"]
    for threads in settings:
        path = folder / f"threads_{threads}.json"
        if not path.exists():
            subprocess.run(
                [sys.executable, "-I", "-m", "nids.review.gate", "--threads", str(threads)]
                + ["--output", str(path)],
                cwd=PROJECT_ROOT,
                env=worker_environment(threads),
                check=True,
            )
    outcome = evaluate_gate([read_json(path) for path in sorted(folder.glob("*.json"))], settings)
    outcome["first_gate_record_sha256"] = file_sha256(review / FIRST_GATE_RECORD)
    outcome["tolerances"] = load_review_config()["tolerances"]
    write_json(outcome, review / "gate2_investigation.json")
    return outcome


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--threads", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()
    run_worker(arguments.threads, arguments.output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
