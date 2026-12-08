"""Run the Milestone 5 stages.

Run with: python -m nids.experiments.run --stage fit
Stages, in order: fit, evaluate, analysis, checks, report. The tuning_audit stage is separate: it
repeats Logistic Regression tuning to record convergence, and uses no test rows.

Stages resume after an interruption, skipping work that is already saved.
"""

import argparse
import json
import sys
import time
from pathlib import Path

from nids.config import Config, ConfigError, load_config
from nids.data.loading import SchemaError, load_all_days
from nids.data.policy import DEFAULT_POLICY_PATH, PRIMARY_SCENARIO, load_policy
from nids.experiments.package import PackageInputs, PackageIntegrityError, verify_package
from nids.experiments.report import write_report
from nids.experiments.runner import (
    RunFolders,
    audit_tuning_convergence,
    run_evaluate_stage,
    run_fit_stage,
    scenario_data,
)
from nids.models.data import SplitMismatchError, check_against_saved_assignments
from nids.models.pipeline import SelectionIntegrityError
from nids.models.run import resource_summary
from nids.models.settings import load_settings
from nids.review.manifest import EvidenceProtectedError, refuse_after_protection

RUN_NAME = "m5"
SETTINGS_PATH = Path(__file__).resolve().parents[3] / "configs" / "m5.toml"


def package_inputs(config: Config) -> PackageInputs:
    return PackageInputs(
        dataset_archive=config.paths.data_raw / config.dataset.archive_name,
        dataset_sha256=config.dataset.sha256,
        policy_file=DEFAULT_POLICY_PATH,
        experiment_config_file=SETTINGS_PATH,
        base_config_file=config.source_path,
        split_assignments=config.paths.data_processed / "split_assignments.parquet",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--stage",
        choices=["fit", "tuning_audit", "evaluate", "verify", "analysis", "checks", "report"],
        required=True,
    )
    stage = parser.parse_args().stage

    started = time.perf_counter()
    config = load_config()
    if stage != "verify":
        try:
            refuse_after_protection(config.paths.results, f"The M5 {stage} stage")
        except EvidenceProtectedError as error:
            print(f"[FAIL] {error}")
            return 1
    folders = RunFolders(config.paths.results / RUN_NAME, config.paths.models / RUN_NAME)
    inputs = package_inputs(config)
    try:
        policy = load_policy()
        settings = load_settings(SETTINGS_PATH)
        if stage == "report":
            write_report(folders, config.paths.results.parent / "docs")
            return 0
        if stage == "verify":
            print(f"Package verified: {verify_package(inputs, folders.root, folders.models)}")
            return 0

        frame = load_all_days(config.paths.data_raw / config.dataset.extract_dir)
        if stage == "fit":
            primary = scenario_data(frame, policy, settings, config.seed, PRIMARY_SCENARIO)
            check_against_saved_assignments(
                primary.frame, primary.splits, list(primary.splits), inputs.split_assignments
            )
            del primary
            run_fit_stage(frame, policy, settings, folders, config, inputs)
        elif stage == "tuning_audit":
            data = scenario_data(frame, policy, settings, config.seed, PRIMARY_SCENARIO)
            audit_tuning_convergence(data, settings, folders, "logistic_regression")
        elif stage == "evaluate":
            print(run_evaluate_stage(frame, policy, settings, folders, config, inputs))
        elif stage == "checks":
            from nids.experiments.checks import run_checks

            verify_package(inputs, folders.root, folders.models)
            run_checks(frame, policy, settings, folders, config)
        else:
            from nids.experiments.analysis import run_analysis

            verify_package(inputs, folders.root, folders.models)
            data = scenario_data(frame, policy, settings, config.seed, PRIMARY_SCENARIO)
            run_analysis(data, settings, folders)
    except (
        ConfigError,
        SchemaError,
        SplitMismatchError,
        SelectionIntegrityError,
        PackageIntegrityError,
        OSError,
    ) as error:
        print(f"[FAIL] {error}")
        return 1

    usage = resource_summary(started)
    path = folders.root / f"resources_{stage}.json"
    history = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    path.write_text(json.dumps([*history, usage], indent=2), encoding="utf-8")
    print(f"Stage {stage} complete: {usage}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
