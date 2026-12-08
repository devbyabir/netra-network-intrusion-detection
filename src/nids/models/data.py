"""Rebuild the approved experiment data, and prove it matches the reviewed splits."""

import pandas as pd

from nids.config import Config
from nids.data.leakage import compute_hashes, verify_split
from nids.data.loading import load_all_days
from nids.data.policy import PRIMARY_SCENARIO, ExperimentPolicy
from nids.data.prepare import build_all_splits
from nids.data.preprocessing import (
    add_label_columns,
    apply_scenario,
    clean_values,
    verify_label_mapping,
)
from nids.data.splits import TEST, TRAIN, VALIDATION, Split
from nids.data.tasks import plan_multiclass
from nids.models.pipeline import ExperimentData
from nids.models.settings import ModelSettings


class SplitMismatchError(RuntimeError):
    """Raised when rebuilt splits differ from the saved, reviewed ones."""


def check_against_saved_assignments(
    frame: pd.DataFrame, splits: dict[str, Split], names: list[str], path
) -> None:
    saved = pd.read_parquet(path)
    if len(saved) != len(frame) or not (saved["id"].to_numpy() == frame["id"].to_numpy()).all():
        raise SplitMismatchError("Rows differ from the saved split assignments.")
    for name in names:
        roles = saved[name].astype(str).to_numpy()
        for role in (TRAIN, VALIDATION, TEST):
            positions = split_rows = splits[name].roles[role]
            if len(split_rows) != (roles == role).sum() or (roles[positions] != role).any():
                raise SplitMismatchError(f"{name}/{role} differs from the saved assignment.")


def build_experiment_data(
    frame: pd.DataFrame,
    policy: ExperimentPolicy,
    settings: ModelSettings,
    seed: int,
    scenario_name: str = PRIMARY_SCENARIO,
) -> ExperimentData:
    """Apply the approved cleaning, labels and splits, then re-run the hard checks."""
    cleaned, _ = clean_values(frame)
    scenario = policy.scenarios[scenario_name]
    prepared = apply_scenario(add_label_columns(cleaned), scenario)
    verify_label_mapping(prepared, scenario)
    primary = prepared.frame

    splits = {split.name: split for split in build_all_splits(primary, policy, seed)}
    used = set(settings.run["binary_splits"]) | set(settings.run["multiclass_splits"])
    used |= set(settings.gap_sensitivity["splits"])
    for name in used:
        verify_split(primary, splits[name], policy.splits.test_days)

    plans = {
        name: plan_multiclass(
            primary, splits[name], policy.min_test_flows, policy.low_confidence_flows
        )
        for name in settings.run["multiclass_splits"]
    }
    return ExperimentData(
        frame=primary,
        splits=splits,
        multiclass_plans=plans,
        hashes=compute_hashes(primary, policy.primary_feature_set),
        feature_set=policy.primary_feature_set,
        low_confidence_flows=policy.low_confidence_flows,
    )


def load_experiment_data(
    config: Config, policy: ExperimentPolicy, settings: ModelSettings
) -> ExperimentData:
    frame = load_all_days(config.paths.data_raw / config.dataset.extract_dir)
    data = build_experiment_data(frame, policy, settings, config.seed)
    used = sorted(
        set(settings.run["binary_splits"])
        | set(settings.run["multiclass_splits"])
        | set(settings.gap_sensitivity["splits"])
    )
    check_against_saved_assignments(
        data.frame,
        data.splits,
        used,
        config.paths.data_processed / "split_assignments.parquet",
    )
    return data
