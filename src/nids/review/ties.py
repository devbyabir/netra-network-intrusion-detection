"""Investigate scoring repeatability and threshold ties.

A worker process runs at one thread setting, because thread limits must be set before numerical
libraries load. Run with: python -m nids.review.ties --threads 4 --output path.json
"""

import argparse
import math
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from sklearn.ensemble import RandomForestClassifier

from nids.config import load_config
from nids.data.loading import load_all_days
from nids.data.policy import PRIMARY_SCENARIO, load_policy
from nids.experiments.run import RUN_NAME, SETTINGS_PATH
from nids.experiments.runner import RunFolders, scenario_data
from nids.models.estimators import attack_scores
from nids.models.scoring import (
    deterministic_scores,
    fixed_order_forest_scores,
    forest_input,
    single_thread_scores,
    tree_probabilities,
)
from nids.models.settings import load_settings
from nids.review.common import (
    PROJECT_ROOT,
    array_sha256,
    job_of,
    job_rows,
    load_frozen_model,
    load_review_config,
    read_json,
    thresholds_from_scores,
    write_json,
)

THREAD_VARIABLES = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")
PRIMARY_POINT = "fpr_0.01"
ALL_THREADS = -1


def methods_for(model, threads: int) -> dict:
    """Name the scoring methods tried at this thread setting.

    Forest `saved_setting` uses all threads as frozen, so it runs only at the all-thread setting.
    Other models' library code is what the thread limit is testing.
    """
    workers = ALL_THREADS if threads == 0 else threads
    if isinstance(model.named_steps["model"], RandomForestClassifier):
        methods = {
            "fixed_order": lambda m, x: fixed_order_forest_scores(m, x, workers),
        }
        if threads == 0:
            methods["saved_setting"] = attack_scores
        if threads == 1:
            methods["library_single_thread"] = single_thread_scores
        return methods
    return {"saved_setting": attack_scores, "deterministic": deterministic_scores}


def score_once(method, model, frame, rows, budgets: list[float]) -> dict:
    calibration = method(model, frame.iloc[rows.calibration])
    test = method(model, frame.iloc[rows.test])
    thresholds = thresholds_from_scores(rows.calibration_target, calibration, budgets)
    value = thresholds[PRIMARY_POINT]["threshold"]
    benign, attack = rows.test_target == 0, rows.test_target == 1
    return {
        "calibration_sha256": array_sha256(calibration),
        "test_sha256": array_sha256(test),
        "thresholds_hex": {k: float(v["threshold"]).hex() for k, v in thresholds.items()},
        "false_positives_strict": int(((test > value) & benign).sum()),
        "false_positives_inclusive": int(((test >= value) & benign).sum()),
        "true_positives_strict": int(((test > value) & attack).sum()),
        "true_positives_inclusive": int(((test >= value) & attack).sum()),
        "calibration_fpr": thresholds[PRIMARY_POINT]["validation_fpr"],
    }


def invariance(model, frame, rows, config: dict) -> dict:
    """Check that a flow's score does not depend on its position or batch."""
    test = rows.test
    reference = deterministic_scores(model, frame.iloc[test])
    order = np.random.default_rng(config["shuffle_seed"]).permutation(len(test))
    shuffled = deterministic_scores(model, frame.iloc[test[order]])
    restored = np.empty_like(shuffled)
    restored[order] = shuffled
    results = {"same_after_shuffling": bool(np.array_equal(reference, restored))}
    for size in config["batch_rows"]:
        parts = [
            deterministic_scores(model, frame.iloc[test[start : start + size]])
            for start in range(0, len(test), size)
        ]
        results[f"same_in_batches_of_{size}"] = bool(
            np.array_equal(reference, np.concatenate(parts))
        )
    return results


def exact_sum_reference(model, frame, rows, budgets: list[float]) -> dict:
    """Separate true ties from rounding near-ties, using exactly rounded sums on tied flows."""
    calibration = deterministic_scores(model, frame.iloc[rows.calibration])
    test = deterministic_scores(model, frame.iloc[rows.test])
    value = thresholds_from_scores(rows.calibration_target, calibration, budgets)[PRIMARY_POINT][
        "threshold"
    ]
    near = rows.test[np.abs(test - value) <= 1e-12]
    values = forest_input(model, frame.iloc[near])
    per_tree = np.column_stack(tree_probabilities(model, values, 1))
    exact = np.array([math.fsum(row) for row in per_tree])
    leaves = model.named_steps["model"].apply(values)
    return {
        "flows_near_threshold": int(len(near)),
        "distinct_fixed_order_scores": int(len(np.unique(test[np.abs(test - value) <= 1e-12]))),
        "distinct_exact_sums": int(len(np.unique(exact))),
        "distinct_leaf_paths": int(len(np.unique(leaves, axis=0))),
        "flows_exactly_on_threshold": int((test == value).sum()),
    }


def run_worker(threads: int, output: Path) -> None:
    config = load_config()
    review = load_review_config()
    gate = review["gate"]
    settings = load_settings(SETTINGS_PATH)
    budgets = settings.run["fpr_budgets"]
    folders = RunFolders(config.paths.results / RUN_NAME, config.paths.models / RUN_NAME)
    frame = load_all_days(config.paths.data_raw / config.dataset.extract_dir)
    data = scenario_data(frame, load_policy(), settings, config.seed, PRIMARY_SCENARIO)
    results = {"threads": threads, "jobs": {}}
    for family, keys in gate["jobs"].items():
        for key in keys:
            started = time.perf_counter()
            rows = job_rows(data, job_of(folders, key)["split"])
            entry = {"model_type": family, "methods": {}}
            for name, method in methods_for(load_frozen_model(folders, key), threads).items():
                entry["methods"][name] = [
                    score_once(method, load_frozen_model(folders, key), data.frame, rows, budgets)
                    for _ in range(gate["repeats"])
                ]
            if threads == 0 and key == keys[0]:
                model = load_frozen_model(folders, key)
                entry["invariance"] = invariance(model, data.frame, rows, gate)
            if threads == 0 and key == review["exact_sum"]["job"]:
                model = load_frozen_model(folders, key)
                entry["exact_sum"] = exact_sum_reference(model, data.frame, rows, budgets)
            entry["seconds"] = round(time.perf_counter() - started, 1)
            results["jobs"][key] = entry
            print(f"  threads={threads} {key} {entry['seconds']}s", flush=True)
    write_json(results, output)


def worker_environment(threads: int) -> dict:
    environment = dict(os.environ)
    for name in THREAD_VARIABLES:
        environment.pop(name, None)
        if threads:
            environment[name] = str(threads)
    return environment


def run_all_workers(folder: Path) -> None:
    """Run each thread setting in its own process. Finished settings are not repeated."""
    for threads in load_review_config()["gate"]["thread_counts"]:
        output = folder / f"threads_{threads}.json"
        if output.exists():
            continue
        subprocess.run(
            [sys.executable, "-I", "-m", "nids.review.ties", "--threads", str(threads)]
            + ["--output", str(output)],
            cwd=PROJECT_ROOT,
            env=worker_environment(threads),
            check=True,
        )


def distinct(runs: list[dict], field: str) -> int:
    return len({str(run[field]) for run in runs})


def summarize_method(runs: list[dict]) -> dict:
    return {
        "repeats": len(runs),
        "distinct_calibration_scores": distinct(runs, "calibration_sha256"),
        "distinct_test_scores": distinct(runs, "test_sha256"),
        "distinct_thresholds": distinct(runs, "thresholds_hex"),
        "false_positives_strict": sorted({run["false_positives_strict"] for run in runs}),
        "false_positives_inclusive": sorted({run["false_positives_inclusive"] for run in runs}),
        "true_positives_strict": sorted({run["true_positives_strict"] for run in runs}),
        "true_positives_inclusive": sorted({run["true_positives_inclusive"] for run in runs}),
        "largest_calibration_fpr": max(run["calibration_fpr"] for run in runs),
    }


def method_used_in_v2(entry: dict) -> str:
    return "fixed_order" if entry["model_type"] == "random_forest" else "deterministic"


def evaluate_gate(workers: list[dict]) -> dict:
    """Pass only if chosen scoring gives identical bytes in every repeat at every setting."""
    jobs, failures = {}, []
    keys = list(workers[0]["jobs"])
    for key in keys:
        entries = {worker["threads"]: worker["jobs"][key] for worker in workers}
        chosen = method_used_in_v2(next(iter(entries.values())))
        runs = [run for entry in entries.values() for run in entry["methods"][chosen]]
        summary = summarize_method(runs)
        by_setting = {
            str(threads): {name: summarize_method(runs) for name, runs in entry["methods"].items()}
            for threads, entry in entries.items()
        }
        identical = all(
            summary[field] == 1
            for field in (
                "distinct_calibration_scores",
                "distinct_test_scores",
                "distinct_thresholds",
            )
        )
        if not identical:
            failures.append(key)
        jobs[key] = {
            "chosen_method": chosen,
            "identical_everywhere": identical,
            "runs_compared": len(runs),
            "chosen": summary,
            "by_thread_setting": by_setting,
        }
    extras = {
        key: {
            name: worker["jobs"][key][name]
            for name in ("invariance", "exact_sum")
            if name in worker["jobs"][key]
        }
        for worker in workers
        for key in keys
        if {"invariance", "exact_sum"} & worker["jobs"][key].keys()
    }
    invariance_failures = [
        key
        for key, item in extras.items()
        if "invariance" in item and not all(item["invariance"].values())
    ]
    return {
        "gate_passed": not failures and not invariance_failures,
        "failed_jobs": failures,
        "invariance_failures": invariance_failures,
        "jobs": jobs,
        "extras": extras,
    }


def run_investigation(folder: Path, output: Path) -> dict:
    run_all_workers(folder)
    workers = [read_json(path) for path in sorted(folder.glob("threads_*.json"))]
    result = evaluate_gate(workers)
    write_json(result, output)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--threads", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()
    run_worker(arguments.threads, arguments.output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
