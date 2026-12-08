"""Check splits for leakage, and define the unseen-pattern evaluation.

Hard rules raise an error, because a split that breaks them must never be used. Softer
risks, such as repeated patterns, are measured and reported, because they cannot all be
removed and pretending otherwise would be misleading.
"""

from dataclasses import dataclass

import numpy as np
import pandas as pd

from nids.data.features import get_feature_columns, structural_columns
from nids.data.splits import REFIT_TRAIN, TEST, TRAIN, VALIDATION, Split

TCP = 6
UDP = 17
RUN_GAP = pd.Timedelta(minutes=10)  # A longer pause starts a new attack run.


class LeakageError(RuntimeError):
    """Raised when a split breaks a rule that must always hold."""


@dataclass(frozen=True)
class PatternHashes:
    """One hash per row, computed once and reused for every split."""

    exact: np.ndarray  # All features in the set, including timing.
    structural: np.ndarray  # Non-timing features only.


def compute_hashes(frame: pd.DataFrame, feature_set: str) -> PatternHashes:
    exact = pd.util.hash_pandas_object(frame[get_feature_columns(feature_set)], index=False)
    structural = pd.util.hash_pandas_object(frame[structural_columns(feature_set)], index=False)
    return PatternHashes(exact.to_numpy(), structural.to_numpy())


def check_roles_are_disjoint(split: Split) -> None:
    """No row may appear in two of train, validation and test."""
    primary_roles = [TRAIN, VALIDATION, TEST]
    for index, first in enumerate(primary_roles):
        for second in primary_roles[index + 1 :]:
            shared = np.intersect1d(split.roles[first], split.roles[second])
            if len(shared):
                raise LeakageError(f"{split.name}: {len(shared)} rows in {first} and {second}.")
    if REFIT_TRAIN in split.roles and len(
        np.intersect1d(split.roles[REFIT_TRAIN], split.roles[TEST])
    ):
        raise LeakageError(f"{split.name}: refit data overlaps the test set.")


def check_days_are_isolated(frame: pd.DataFrame, split: Split, test_days: tuple[str, ...]) -> None:
    """Test days must never reach any role used for fitting or selection."""
    for role, positions in split.roles.items():
        days = set(frame["day"].iloc[positions])
        if role == TEST:
            if days - set(test_days):
                raise LeakageError(f"{split.name}: test contains other days: {days}.")
        elif days & set(test_days):
            raise LeakageError(f"{split.name}: {role} contains a test day.")


def check_chronology(frame: pd.DataFrame, split: Split) -> None:
    """Within each group, train must end a full gap before validation, and so on."""
    gap = pd.Timedelta(seconds=split.gap_seconds)
    role_frames = {
        role: frame.iloc[split.roles[role]][["original_label", "day", "timestamp_parsed"]]
        for role in (TRAIN, VALIDATION, TEST)
    }
    latest = {
        role: rows.groupby(["original_label", "day"])["timestamp_parsed"].max()
        for role, rows in role_frames.items()
    }
    earliest = {
        role: rows.groupby(["original_label", "day"])["timestamp_parsed"].min()
        for role, rows in role_frames.items()
    }
    for before, after in ((TRAIN, VALIDATION), (VALIDATION, TEST), (TRAIN, TEST)):
        pair = pd.concat([latest[before], earliest[after]], axis=1, keys=["end", "start"]).dropna()
        broken = pair[pair["end"] + gap > pair["start"]]
        if len(broken):
            raise LeakageError(
                f"{split.name}: {before} ends too close to {after} for {list(broken.index)[:3]}."
            )


def check_families_absent(frame: pd.DataFrame, split: Split) -> None:
    """A held-out family must not appear in training or validation in any form."""
    for role in (TRAIN, VALIDATION):
        present = frame["family"].iloc[split.roles[role]].isin(split.held_out_families)
        if present.any():
            raise LeakageError(f"{split.name}: held-out family found in {role}.")
    test_rows = frame.iloc[split.roles[TEST]]
    attacks = test_rows[test_rows["binary_target"] == 1]
    if not attacks["family"].isin(split.held_out_families).all():
        raise LeakageError(f"{split.name}: test contains attacks from other families.")


def verify_split(frame: pd.DataFrame, split: Split, test_days: tuple[str, ...]) -> list[str]:
    """Run every hard check that applies. Returns the names of the checks that passed."""
    check_roles_are_disjoint(split)
    passed = ["roles disjoint"]
    if split.name.startswith("friday"):
        check_days_are_isolated(frame, split, test_days)
        passed.append("test days isolated")
    if split.gap_seconds is not None and not split.held_out_families:
        check_chronology(frame, split)
        passed.append("chronology and gap")
    if split.held_out_families:
        check_families_absent(frame, split)
        passed.append("held-out families absent")
    return passed


def unseen_pattern_mask(hashes: PatternHashes, train: np.ndarray, test: np.ndarray) -> np.ndarray:
    """Mark test rows whose non-timing pattern never occurs in training.

    Policy: only the test set is filtered, and training is never changed. Timing is ignored
    because repeats of a flow rarely match to the microsecond.
    """
    return ~np.isin(hashes.structural[test], hashes.structural[train])


def evaluation_subsets(
    frame: pd.DataFrame, hashes: PatternHashes, train: np.ndarray, test: np.ndarray
) -> dict[str, np.ndarray]:
    """Return the test populations every result must be reported on."""
    protocol = frame["Protocol"].to_numpy()[test]
    unseen = unseen_pattern_mask(hashes, train, test)
    return {
        "all_flows": test,
        "tcp": test[protocol == TCP],
        "udp": test[protocol == UDP],
        "unseen_pattern": test[unseen],
        "unseen_pattern_tcp": test[unseen & (protocol == TCP)],
        "unseen_pattern_udp": test[unseen & (protocol == UDP)],
        "excluding_reverse_scan_flows": test[~frame["reverse_scan_flow"].to_numpy()[test]],
        "excluding_attempted": test[~frame["attempted"].to_numpy()[test]],
    }


def group_leakage_report(
    frame: pd.DataFrame, hashes: PatternHashes, train: np.ndarray, test: np.ndarray
) -> dict:
    """Measure the links between train and test that remain after every filter."""
    test_rows = frame.iloc[test]
    train_rows = frame.iloc[train]
    is_attack = (test_rows["binary_target"] == 1).to_numpy()
    exact = np.isin(hashes.exact[test], hashes.exact[train])
    structural = np.isin(hashes.structural[test], hashes.structural[train])
    shared_flow_id = test_rows["Flow ID"].isin(set(train_rows["Flow ID"])).to_numpy()
    train_attack_sources = set(train_rows.loc[train_rows["binary_target"] == 1, "Src IP"])
    shared_source = test_rows["Src IP"].isin(train_attack_sources).to_numpy()
    train_attack_labels = set(train_rows.loc[train_rows["binary_target"] == 1, "analysis_label"])
    attacks = test_rows[is_attack]
    train_benign = train_rows["binary_target"].to_numpy() == 0
    train_attempted = train_rows["attempted"].to_numpy()
    true_benign_patterns = hashes.structural[train[train_benign & ~train_attempted]]
    attempted_patterns = hashes.structural[train[train_benign & train_attempted]]
    matches_true_benign = np.isin(hashes.structural[test], true_benign_patterns)
    matches_attempted = np.isin(hashes.structural[test], attempted_patterns)
    return {
        "test_rows": len(test),
        "test_attack_rows": int(is_attack.sum()),
        "exact_vector_in_train": int(exact.sum()),
        "exact_vector_in_train_attack": int((exact & is_attack).sum()),
        "pattern_in_train": int(structural.sum()),
        "pattern_in_train_attack": int((structural & is_attack).sum()),
        "unseen_pattern_rows": int((~structural).sum()),
        "unseen_pattern_attack": int((~structural & is_attack).sum()),
        "flow_id_in_train": int(shared_flow_id.sum()),
        "flow_id_in_train_attack": int((shared_flow_id & is_attack).sum()),
        "attack_rows_from_training_attack_source": int((shared_source & is_attack).sum()),
        "attack_pattern_matches_true_benign_in_train": int((matches_true_benign & is_attack).sum()),
        "attack_pattern_matches_attempted_in_train": int((matches_attempted & is_attack).sum()),
        "attack_labels_also_in_train": sorted(set(attacks["analysis_label"]) & train_attack_labels),
        "unseen_pattern_attack_by_label": test_rows.loc[~structural & is_attack, "analysis_label"]
        .value_counts()
        .to_dict(),
    }


def pattern_conflicts(frame: pd.DataFrame, feature_set: str) -> dict:
    """Count attack flows whose non-timing pattern also appears as a benign flow.

    Such flows cannot be told apart from benign traffic without timing, whatever the model.
    Matches are split by source, because relabelling Attempted flows adds to them.
    """
    hashes = compute_hashes(frame, feature_set).structural
    is_attack = (frame["binary_target"] == 1).to_numpy()
    attempted = frame["attempted"].to_numpy()
    true_benign = np.isin(hashes, hashes[~is_attack & ~attempted])
    attempted_benign = np.isin(hashes, hashes[~is_attack & attempted])
    result = {}
    for label, rows in frame[is_attack].groupby("analysis_label"):
        positions = frame.index.get_indexer(rows.index)
        result[label] = {
            "flows": len(rows),
            "matches_true_benign": int(true_benign[positions].sum()),
            "matches_attempted": int(attempted_benign[positions].sum()),
            "matches_only_attempted": int(
                (attempted_benign[positions] & ~true_benign[positions]).sum()
            ),
        }
    return result


def attack_run_ids(frame: pd.DataFrame) -> pd.Series:
    """Number each attack label's runs, starting a new run after a long pause."""
    attacks = frame[frame["binary_target"] == 1]
    ordered = attacks.sort_values("timestamp_parsed")
    gaps = ordered.groupby("analysis_label")["timestamp_parsed"].diff()
    runs = (gaps > RUN_GAP).groupby(ordered["analysis_label"]).cumsum()
    return runs.reindex(frame.index)


def attack_run_overlap(
    frame: pd.DataFrame, run_ids: pd.Series, train: np.ndarray, test: np.ndarray
) -> dict:
    """For each attack label, count runs present in training, in test, and in both."""
    result = {}
    runs = run_ids.to_numpy()
    labels = frame["analysis_label"].to_numpy()
    attack = (frame["binary_target"] == 1).to_numpy()
    for label in sorted(set(labels[test][attack[test]])):
        in_train = set(runs[train][attack[train] & (labels[train] == label)])
        in_test = set(runs[test][attack[test] & (labels[test] == label)])
        result[label] = {
            "runs_in_train": len(in_train),
            "runs_in_test": len(in_test),
            "runs_in_both": len(in_train & in_test),
        }
    return result
