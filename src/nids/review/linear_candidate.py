"""Test a candidate fix for the failed gate on Logistic Regression.

The gate's own record is not changed, so this cannot unblock scoring v2. It gives the owner evidence
for a decision. Run with: python -m nids.review.linear_candidate --threads 4 --output path.json
"""

import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np

from nids.config import load_config
from nids.data.loading import load_all_days
from nids.data.policy import PRIMARY_SCENARIO, load_policy
from nids.experiments.run import RUN_NAME, SETTINGS_PATH
from nids.experiments.runner import RunFolders, scenario_data
from nids.models.estimators import attack_scores
from nids.models.scoring import fixed_order_linear_scores
from nids.models.settings import load_settings
from nids.review.common import (
    PROJECT_ROOT,
    job_of,
    job_rows,
    load_frozen_model,
    load_review_config,
    read_json,
    write_json,
)
from nids.review.ties import score_once, summarize_method, worker_environment


def order_and_batches(model, frame, rows, gate: dict) -> dict:
    test = rows.test
    reference = fixed_order_linear_scores(model, frame.iloc[test])
    order = np.random.default_rng(gate["shuffle_seed"]).permutation(len(test))
    restored = np.empty_like(reference)
    restored[order] = fixed_order_linear_scores(model, frame.iloc[test[order]])
    results = {"same_after_shuffling": bool(np.array_equal(reference, restored))}
    for size in gate["batch_rows"]:
        parts = [
            fixed_order_linear_scores(model, frame.iloc[test[start : start + size]])
            for start in range(0, len(test), size)
        ]
        results[f"same_in_batches_of_{size}"] = bool(
            np.array_equal(reference, np.concatenate(parts))
        )
    library = attack_scores(model, frame.iloc[test])
    results["largest_difference_from_library"] = float(np.abs(reference - library).max())
    return results


def run_worker(threads: int, output: Path) -> None:
    config = load_config()
    gate = load_review_config()["gate"]
    settings = load_settings(SETTINGS_PATH)
    folders = RunFolders(config.paths.results / RUN_NAME, config.paths.models / RUN_NAME)
    frame = load_all_days(config.paths.data_raw / config.dataset.extract_dir)
    data = scenario_data(frame, load_policy(), settings, config.seed, PRIMARY_SCENARIO)
    results = {"threads": threads, "jobs": {}}
    for key in gate["jobs"]["logistic_regression"]:
        rows = job_rows(data, job_of(folders, key)["split"])
        model = load_frozen_model(folders, key)
        results["jobs"][key] = {
            "runs": [
                score_once(
                    fixed_order_linear_scores,
                    model,
                    data.frame,
                    rows,
                    settings.run["fpr_budgets"],
                )
                for _ in range(gate["repeats"])
            ],
            "invariance": order_and_batches(model, data.frame, rows, gate),
        }
        print(f"  threads={threads} {key}", flush=True)
    write_json(results, output)


def summarize(workers: list[dict]) -> dict:
    jobs = {}
    for key in workers[0]["jobs"]:
        runs = [run for worker in workers for run in worker["jobs"][key]["runs"]]
        summary = summarize_method(runs)
        invariance = [worker["jobs"][key]["invariance"] for worker in workers]
        jobs[key] = {
            "runs_compared": len(runs),
            "identical_everywhere": all(
                summary[field] == 1
                for field in (
                    "distinct_calibration_scores",
                    "distinct_test_scores",
                    "distinct_thresholds",
                )
            ),
            "invariant": all(
                value
                for item in invariance
                for name, value in item.items()
                if name.startswith("same")
            ),
            "largest_difference_from_library": max(
                item["largest_difference_from_library"] for item in invariance
            ),
            "summary": summary,
        }
    passed = all(job["identical_everywhere"] and job["invariant"] for job in jobs.values())
    return {"candidate_passed": passed, "jobs": jobs}


def run_candidate(folder: Path, output: Path) -> dict:
    for threads in load_review_config()["gate"]["thread_counts"]:
        path = folder / f"threads_{threads}.json"
        if not path.exists():
            subprocess.run(
                [sys.executable, "-I", "-m", "nids.review.linear_candidate"]
                + ["--threads", str(threads), "--output", str(path)],
                cwd=PROJECT_ROOT,
                env=worker_environment(threads),
                check=True,
            )
    result = summarize([read_json(path) for path in sorted(folder.glob("threads_*.json"))])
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
