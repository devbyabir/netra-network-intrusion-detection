"""Build and verify every split, and save the evidence.

Run with: python -m nids.data.prepare

This fits only the preprocessing pipeline, as a check. It trains no model.
"""

import json
import sys
from datetime import UTC, datetime

import numpy as np
import pandas as pd

from nids.config import Config, ConfigError, load_config
from nids.data.features import (
    FEATURE_SET_EXCLUSIONS,
    build_preprocessor,
    get_feature_columns,
    structural_columns,
)
from nids.data.leakage import (
    LeakageError,
    PatternHashes,
    attack_run_ids,
    attack_run_overlap,
    compute_hashes,
    evaluation_subsets,
    group_leakage_report,
    pattern_conflicts,
    verify_split,
)
from nids.data.loading import SchemaError, load_all_days
from nids.data.policy import PRIMARY_SCENARIO, ExperimentPolicy, load_policy
from nids.data.prepare_report import render_tables
from nids.data.preprocessing import (
    add_label_columns,
    apply_scenario,
    clean_values,
    verify_label_mapping,
)
from nids.data.schema import FEATURE_SCHEMA_VERSION
from nids.data.splits import (
    REFIT_TRAIN,
    TEST,
    TRAIN,
    VALIDATION,
    Split,
    attack_families,
    build_friday_calibrated,
    build_friday_holdout,
    build_leave_family_out,
    build_random_split,
    build_time_blocked,
    role_labels,
)
from nids.data.tasks import multiclass_positions, plan_multiclass
from nids.reproducibility import build_run_manifest, settings_sha256, write_run_manifest
from nids.review.manifest import EvidenceProtectedError, refuse_after_protection


def build_all_splits(frame: pd.DataFrame, policy: ExperimentPolicy, seed: int) -> list[Split]:
    settings = policy.splits
    time_blocked = {
        gap: build_time_blocked(frame, settings, gap) for gap in settings.gap_sensitivity_seconds
    }
    base = time_blocked[settings.default_gap_seconds]
    held_out = [(family,) for family in attack_families(frame)]
    held_out += list(policy.joint_holdouts)
    return [
        build_random_split(frame, settings, seed),
        build_friday_holdout(frame, settings),
        build_friday_calibrated(frame, settings),
        *time_blocked.values(),
        *(build_leave_family_out(frame, base, families) for families in held_out),
    ]


def summarize_split(
    frame: pd.DataFrame,
    split: Split,
    hashes: PatternHashes,
    run_ids: pd.Series,
    test_days: tuple[str, ...],
) -> dict:
    checks = verify_split(frame, split, test_days)
    train = split.roles[REFIT_TRAIN] if REFIT_TRAIN in split.roles else split.roles[TRAIN]
    test = split.roles[TEST]
    subsets = evaluation_subsets(frame, hashes, train, test)
    target = frame["binary_target"].to_numpy()
    return {
        "name": split.name,
        "purpose": split.purpose,
        "tasks": list(split.tasks),
        "limitations": list(split.limitations),
        "excluded": split.excluded,
        "unsplit_groups": list(split.unsplit_groups),
        "block_records": list(split.block_records),
        "attack_run_overlap": attack_run_overlap(frame, run_ids, train, test),
        "checks_passed": checks,
        "roles": {
            role: {
                "rows": len(positions),
                "attack": int(target[positions].sum()),
                "labels": role_labels(frame, positions),
            }
            for role, positions in split.roles.items()
        },
        "evaluation_subsets": {
            name: {"rows": len(rows), "attack": int(target[rows].sum())}
            for name, rows in subsets.items()
        },
        "leakage_compared_with": REFIT_TRAIN if REFIT_TRAIN in split.roles else TRAIN,
        "group_leakage": group_leakage_report(frame, hashes, train, test),
    }


def validate_gap(
    frame: pd.DataFrame,
    split: Split,
    policy: ExperimentPolicy,
    run_ids: pd.Series,
    hashes: PatternHashes,
) -> dict:
    """Summarize whether a gap value keeps the classes needed for evaluation."""
    plan = plan_multiclass(frame, split, policy.min_test_flows, policy.low_confidence_flows)
    train, test = split.roles[TRAIN], split.roles[TEST]
    leakage = group_leakage_report(frame, hashes, train, test)
    overlap = attack_run_overlap(frame, run_ids, train, test)
    unsplit_attacks = [
        record["label"]
        for record in split.block_records
        if not record["was_split"]
        and record["label"] in set(frame.loc[frame["binary_target"] == 1, "analysis_label"])
    ]
    return {
        "split": split.name,
        "gap_seconds": split.gap_seconds,
        "purged": split.excluded["purged_by_gap"],
        "scored_classes": len(plan.included),
        "not_scored": sorted(plan.excluded),
        "unsplit_confirmed_attacks": unsplit_attacks,
        "test_attack_rows": leakage["test_attack_rows"],
        "pattern_in_train_attack": leakage["pattern_in_train_attack"],
        "classes_sharing_a_run_with_train": sum(
            1 for item in overlap.values() if item["runs_in_both"]
        ),
        "classes_in_test": len(overlap),
    }


def check_preprocessor(frame: pd.DataFrame, split: Split, feature_set: str) -> dict:
    """Fit the preprocessing pipeline on training rows and confirm its output is usable."""
    pipeline = build_preprocessor(feature_set)
    pipeline.fit(frame.iloc[split.roles[TRAIN]])
    output = pipeline.transform(frame.iloc[split.roles[TEST]])
    values = output.to_numpy()
    return {
        "feature_set": feature_set,
        "fitted_on": f"{split.name}/{TRAIN}",
        "output_shape": list(output.shape),
        "missing_after_imputation": int(np.isnan(values).sum()),
        "infinite_after_imputation": int(np.isinf(values).sum()),
    }


def save_assignments(frame: pd.DataFrame, splits: list[Split], config: Config, run_id: str) -> None:
    """Save each row's role in each split, so training can reuse exactly these splits."""
    table = frame[["day", "id"]].copy()
    for split in splits:
        roles = np.full(len(frame), "unused", dtype=object)
        for role in (TRAIN, VALIDATION, TEST):
            roles[split.roles[role]] = role
        table[split.name] = pd.Categorical(roles)
    path = config.paths.data_processed / "split_assignments.parquet"
    table.attrs["run_id"] = run_id
    table.to_parquet(path, index=False)


def run_preparation(frame: pd.DataFrame, policy: ExperimentPolicy, seed: int) -> dict:
    cleaned, cleaning = clean_values(frame)
    labelled = add_label_columns(cleaned)

    scenarios = {}
    prepared = {}
    for name, scenario in policy.scenarios.items():
        data = apply_scenario(labelled, scenario)
        verify_label_mapping(data, scenario)
        prepared[name] = data
        scenarios[name] = data.report

    primary = prepared[PRIMARY_SCENARIO].frame
    feature_set = policy.primary_feature_set
    hashes = compute_hashes(primary, feature_set)
    test_days = policy.splits.test_days
    splits = build_all_splits(primary, policy, seed)
    run_ids = attack_run_ids(primary)
    summaries = [summarize_split(primary, split, hashes, run_ids, test_days) for split in splits]
    by_name = {split.name: split for split in splits}

    default_gap = f"time_blocked_gap{policy.splits.default_gap_seconds}"
    plan = plan_multiclass(
        primary, by_name[default_gap], policy.min_test_flows, policy.low_confidence_flows
    )
    gap_validation = [
        validate_gap(primary, by_name[f"time_blocked_gap{gap}"], policy, run_ids, hashes)
        for gap in policy.splits.gap_sensitivity_seconds
    ]
    multiclass_rows = {
        role: len(multiclass_positions(primary, by_name[default_gap].roles[role], plan))
        for role in (TRAIN, VALIDATION, TEST)
    }

    return {
        "results": {
            "cleaning": cleaning,
            "scenarios": scenarios,
            "feature_sets": {
                name: {
                    "count": len(get_feature_columns(name)),
                    "excluded": list(excluded),
                    "pattern_columns": len(structural_columns(name)),
                    "hash": settings_sha256({"columns": get_feature_columns(name)}),
                }
                for name, excluded in FEATURE_SET_EXCLUSIONS.items()
            },
            "splits": summaries,
            "gap_validation": gap_validation,
            "reverse_scan_flows": int(primary["reverse_scan_flow"].sum()),
            "pattern_conflicts": {
                name: pattern_conflicts(primary, name) for name in ("reference", feature_set)
            },
            "multiclass_plan": {
                "split": default_gap,
                "min_test_flows": plan.min_test_flows,
                "included": list(plan.included),
                "low_confidence": list(plan.low_confidence),
                "excluded": plan.excluded,
                "rows": multiclass_rows,
            },
            "preprocessor_checks": [
                check_preprocessor(primary, by_name["friday_holdout"], name)
                for name in FEATURE_SET_EXCLUSIONS
            ],
        },
        "primary_frame": primary,
        "splits": splits,
    }


def to_plain(value: object) -> object:
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError(f"Cannot save value of type {type(value).__name__}")


def save_results(results: dict, config: Config, policy: ExperimentPolicy, run_id: str) -> None:
    output = config.paths.results / "splits" / run_id
    output.mkdir(parents=True)
    with (output / "split_summary.json").open("w", encoding="utf-8") as file:
        json.dump(results, file, indent=2, default=to_plain)
    manifest = build_run_manifest(
        config.seed,
        config.source_path,
        dataset=config.dataset,
        preprocessing=policy.raw,
        split_strategy="all defined splits (no model)",
        feature_schema_version=FEATURE_SCHEMA_VERSION,
    )
    write_run_manifest(manifest, output / "manifest.json")
    tables_path = config.paths.results.parent / "docs" / "split_tables.md"
    tables_path.write_text(render_tables(results, run_id), encoding="utf-8")


def main() -> int:
    config = load_config()
    try:
        refuse_after_protection(config.paths.results, "Preparation")
    except EvidenceProtectedError as error:
        print(f"[FAIL] {error}")
        return 1
    try:
        policy = load_policy()
        frame = load_all_days(config.paths.data_raw / config.dataset.extract_dir)
        prepared = run_preparation(frame, policy, config.seed)
    except (SchemaError, ConfigError, LeakageError, ValueError, OSError) as error:
        print(f"[FAIL] {error}")
        return 1

    run_id = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    save_results(prepared["results"], config, policy, run_id)
    save_assignments(prepared["primary_frame"], prepared["splits"], config, run_id)
    print(f"Prepared {len(prepared['splits'])} splits. All hard checks passed.")
    print(f"Saved to results/splits/{run_id} and docs/split_tables.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
