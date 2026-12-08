"""Run the stages that answer the independent review of Milestone 5.

Run with: python -m nids.review.run --stage protect

Each stage verifies the protected evidence before and after it runs, and writes only to new
folders. Stages run in the order listed in STAGES.
"""

import argparse
import sys
import time

from nids.config import load_config
from nids.data.loading import load_all_days
from nids.data.policy import PRIMARY_SCENARIO, load_policy
from nids.experiments.package import PackageIntegrityError, verify_package
from nids.experiments.run import RUN_NAME, SETTINGS_PATH, package_inputs
from nids.experiments.runner import RunFolders, scenario_data
from nids.models.run import resource_summary
from nids.models.settings import load_settings
from nids.review import categories, rescore
from nids.review import report as review_report
from nids.review.all_points import compare_all_points
from nids.review.common import PROJECT_ROOT, read_json, require_new_folder, write_json
from nids.review.manifest import EvidenceProtectedError, create_manifest, verify_manifest
from nids.review.wording import WordingError, check_wording

STAGES = [
    "protect",
    "verify-evidence",
    "ties",
    "linear-candidate",
    "gate",
    "selection",
    "score",
    "score-repeat",
    "freeze",
    "categories",
    "all-points",
    "lookalike-scope",
    "report",
    "wording",
]
REPEAT_THREADS = 4
V2_FOLDER = "m5_v2"
GATE_FILE = "gate2_investigation.json"


def m5_folders(config) -> RunFolders:
    return RunFolders(config.paths.results / RUN_NAME, config.paths.models / RUN_NAME)


def primary_data(config):
    settings = load_settings(SETTINGS_PATH)
    frame = load_all_days(config.paths.data_raw / config.dataset.extract_dir)
    return scenario_data(frame, load_policy(), settings, config.seed, PRIMARY_SCENARIO), settings


def require_gate(results) -> None:
    """Scoring v2 may start only after deterministic scoring has passed the gate."""
    path = results / "review" / GATE_FILE
    if not path.exists() or not read_json(path)["gate_passed"]:
        raise EvidenceProtectedError("The deterministic scoring gate has not passed.")


def score_everything(config, output, threads: int, keep_outputs: bool) -> None:
    settings = load_settings(SETTINGS_PATH)
    frame = load_all_days(config.paths.data_raw / config.dataset.extract_dir)
    policy, folders = load_policy(), m5_folders(config)
    for scenario in rescore.SCENARIOS:
        data = scenario_data(frame, policy, settings, config.seed, scenario)
        for key in rescore.binary_keys(folders, scenario):
            rescore.score_job(data, settings, folders, key, output, threads, keep_outputs)


def build_categories(config, v2) -> None:
    settings = load_settings(SETTINGS_PATH)
    frame = load_all_days(config.paths.data_raw / config.dataset.extract_dir)
    policy, folders = load_policy(), m5_folders(config)
    for scenario in rescore.SCENARIOS:
        data = scenario_data(frame, policy, settings, config.seed, scenario)
        if scenario == PRIMARY_SCENARIO:
            write_json(categories.verify_sub_row_counts(data), v2 / "sub_row_counts.json")
        print(f"  {scenario}: {categories.categories_for_scenario(data, folders, v2, scenario)}")


def run_stage(stage: str, config) -> None:
    results = config.paths.results
    review = results / "review"
    if stage == "ties":
        from nids.review.ties import run_investigation

        require_new_folder(review, results)
        outcome = run_investigation(review / "tie_runs", review / "tie_investigation.json")
        print(f"Gate passed: {outcome['gate_passed']}. Failed: {outcome['failed_jobs']}")
    elif stage == "linear-candidate":
        from nids.review.linear_candidate import run_candidate

        outcome = run_candidate(review / "linear_candidate", review / "linear_candidate.json")
        print(f"Candidate passed: {outcome['candidate_passed']}")
    elif stage == "gate":
        from nids.review.gate import run_gate

        outcome = run_gate(review)
        print(f"Gate passed: {outcome['gate_passed']}. Jobs: {outcome['jobs_tested']}.")
        print(f"Failures: {outcome['failures']}")
    elif stage == "selection":
        from nids.review.selection import run_selection_sensitivity

        output = results / "selection_sensitivity"
        require_new_folder(output, results)
        data, settings = primary_data(config)
        run_selection_sensitivity(data, settings, m5_folders(config), output / "results.json")
    elif stage == "wording":
        outcome = check_wording(PROJECT_ROOT)
        write_json(outcome, results / "review" / "wording_check.json")
        print(f"Documents searched: {outcome['documents_searched']}")
        print(f"Missing: {outcome['missing']}. Findings: {outcome['findings']}")
        if not outcome["passed"]:
            raise WordingError("Retired wording remains in a living document.")
    elif stage in (
        "score",
        "score-repeat",
        "freeze",
        "categories",
        "all-points",
        "lookalike-scope",
        "report",
    ):
        v2, repeat = results / V2_FOLDER, results / f"{V2_FOLDER}_repeat"
        require_new_folder(v2, results)
        require_new_folder(repeat, results)
        require_gate(results)
        if stage == "score":
            score_everything(config, v2, rescore.ALL_THREADS, keep_outputs=True)
        elif stage == "score-repeat":
            score_everything(config, repeat, REPEAT_THREADS, keep_outputs=False)
            outcome = rescore.compare_runs(v2, repeat)
            write_json(outcome, v2 / "reproducibility.json")
            print(f"Runs identical: {outcome['identical']} ({outcome['jobs']} jobs)")
        elif stage == "freeze":
            comparison = rescore.compare_with_m5(v2, m5_folders(config))
            print(
                f"Changed from M5: {len(comparison['jobs_changed_from_m5'])}; "
                f"outside tie bounds: {len(comparison['jobs_outside_m5_tie_bounds'])}; "
                f"over budget on calibration: {len(comparison['jobs_over_budget_on_calibration'])}"
            )
            manifest = verify_manifest(PROJECT_ROOT, results)["manifest_sha256"]
            print(rescore.freeze_v2(v2, m5_folders(config), manifest))
        elif stage == "categories":
            build_categories(config, v2)
        elif stage == "lookalike-scope":
            outcome = categories.lookalike_scope(primary_data(config)[0])
            write_json(outcome, v2 / "lookalike_scope.json")
            print(outcome)
        elif stage == "all-points":
            outcome = compare_all_points(primary_data(config)[0], m5_folders(config), v2)
            print(f"Compared: {outcome['job_points_compared']}")
            print(f"Changes: {len(outcome['changes'])}")
            print(f"All within tie bounds: {outcome['all_changes_within_tie_bounds']}")
        else:
            review_report.write_report(v2, config.paths.results.parent / "docs")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", choices=STAGES, required=True)
    stage = parser.parse_args().stage
    started = time.perf_counter()
    config = load_config()
    results = config.paths.results
    try:
        if stage == "protect":
            manifest = create_manifest(PROJECT_ROOT, results)
            print(f"Protected {len(manifest['files'])} files.")
        before = verify_manifest(PROJECT_ROOT, results)
        print(f"Evidence verified: {before}")
        if stage in ("protect", "verify-evidence"):
            return 0
        folders = m5_folders(config)
        verify_package(package_inputs(config), folders.root, folders.models)
        run_stage(stage, config)
        after = verify_manifest(PROJECT_ROOT, results)
        print(f"Evidence verified after stage: {after}")
    except (EvidenceProtectedError, PackageIntegrityError, WordingError, OSError) as error:
        print(f"[FAIL] {error}")
        return 1
    usage = resource_summary(started)
    write_json(usage, results / "review" / f"resources_{stage}.json")
    print(f"Stage {stage} complete: {usage}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
