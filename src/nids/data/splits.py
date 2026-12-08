"""Build train, validation and test sets.

Each split states what it is for and which tasks it supports. Splits hold row positions
into one prepared table, so the data is never copied and cannot drift apart.
"""

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from nids.data.policy import SplitSettings
from nids.data.schema import BENIGN_LABEL

BINARY = "binary"
MULTICLASS = "multiclass"
TRAIN = "train"
VALIDATION = "validation"
TEST = "test"
REFIT_TRAIN = "refit_train"
BLOCK_SCALE_STEP = 0.02
MIN_BLOCK_SCALE = 0.1  # Below this, a block would discard most of a group's rows.


class InvalidSplitError(ValueError):
    """Raised when a split cannot be built or is used for an unsupported task."""


@dataclass(frozen=True)
class Split:
    name: str
    purpose: str
    tasks: tuple[str, ...]
    roles: dict[str, np.ndarray]
    excluded: dict[str, int] = field(default_factory=dict)
    limitations: tuple[str, ...] = ()
    gap_seconds: int | None = None
    held_out_families: tuple[str, ...] = ()
    unsplit_groups: tuple[str, ...] = ()
    block_records: tuple[dict, ...] = ()


def require_task(split: Split, task: str) -> None:
    """Stop any attempt to evaluate a task that a split cannot support."""
    if task not in split.tasks:
        raise InvalidSplitError(f"Split {split.name!r} does not support the {task} task.")


def build_random_split(frame: pd.DataFrame, settings: SplitSettings, seed: int) -> Split:
    """Random stratified split. Reference only, to measure how optimistic it is."""
    positions = np.arange(len(frame))
    labels = frame["analysis_label"].to_numpy()
    test_share = 1 - settings.train_share - settings.validation_share
    rest, test = train_test_split(
        positions, test_size=test_share, random_state=seed, stratify=labels
    )
    validation_of_rest = settings.validation_share / (1 - test_share)
    train, validation = train_test_split(
        rest, test_size=validation_of_rest, random_state=seed, stratify=labels[rest]
    )
    return Split(
        name="random",
        purpose="Reference only: measures how much a random split overstates performance.",
        tasks=(BINARY,),
        roles={TRAIN: np.sort(train), VALIDATION: np.sort(validation), TEST: np.sort(test)},
        limitations=("Repeated flows fall on both sides, so this is never a headline result.",),
    )


def build_friday_holdout(frame: pd.DataFrame, settings: SplitSettings) -> Split:
    """Train on early days, validate on Thursday, and test on Friday.

    Friday is the final test only. `refit_train` allows one refit on all earlier days after
    settings are fixed, so port scans can be present in the final training data.
    """
    day = frame["day"]

    def positions_for(days: tuple[str, ...]) -> np.ndarray:
        return np.flatnonzero(day.isin(days).to_numpy())

    return Split(
        name="friday_holdout",
        purpose="Binary detection on a later day, including attacks with no training examples.",
        tasks=(BINARY,),
        roles={
            TRAIN: positions_for(settings.train_days),
            VALIDATION: positions_for(settings.validation_days),
            TEST: positions_for(settings.test_days),
            REFIT_TRAIN: positions_for(settings.train_days + settings.validation_days),
        },
        limitations=(
            "Binary only: DDoS and Botnet have no training examples.",
            "Benign and attack mix differ by day, so results describe this week only.",
        ),
    )


def build_friday_calibrated(frame: pd.DataFrame, settings: SplitSettings) -> Split:
    """Train through early Thursday, calibrate on late Thursday, and test on Friday.

    One model is both fitted and calibrated here, with no refit afterwards. Its thresholds
    therefore come from rows that the same model never saw. Each Thursday group gives up its
    final share in time, so calibration flows include classes the model has seen.
    """
    gap = pd.Timedelta(seconds=settings.default_gap_seconds).to_timedelta64()
    day = frame["day"].to_numpy()
    timestamps = frame["timestamp_parsed"].to_numpy()
    train_parts = [np.flatnonzero(np.isin(day, settings.train_days))]
    validation_parts, purged, records = [], 0, []
    thursday = np.flatnonzero(np.isin(day, settings.validation_days))
    labels = frame["original_label"].to_numpy()[thursday]
    for label in sorted(set(labels)):
        positions = thursday[labels == label]
        ordered = np.sort(timestamps[positions])
        cut = int(len(ordered) * (1 - settings.calibration_share))
        if cut == 0 or cut == len(ordered):
            train_parts.append(positions)
            records.append({"label": label, "rows": len(positions), "was_split": False})
            continue
        boundary = ordered[cut]
        times = timestamps[positions]
        early = positions[times < boundary - gap]
        late = positions[times >= boundary]
        train_parts.append(early)
        validation_parts.append(late)
        purged += len(positions) - len(early) - len(late)
        records.append(
            {
                "label": label,
                "rows": len(positions),
                "train": len(early),
                "validation": len(late),
                "was_split": True,
                "calibration_first": str(boundary),
            }
        )
    return Split(
        name="friday_calibrated",
        purpose="Binary detection on Friday, with thresholds from unseen late-Thursday flows.",
        tasks=(BINARY,),
        roles={
            TRAIN: np.sort(np.concatenate(train_parts)),
            VALIDATION: np.sort(np.concatenate(validation_parts)),
            TEST: np.flatnonzero(np.isin(day, settings.test_days)),
        },
        excluded={"purged_by_gap": purged},
        limitations=(
            "Binary only: DDoS and Botnet have no training examples.",
            "Calibration covers one late afternoon, so it may not represent a whole day.",
        ),
        gap_seconds=settings.default_gap_seconds,
        block_records=tuple(records),
    )


def locate_blocks(
    ordered: np.ndarray, settings: SplitSettings, gap: np.timedelta64
) -> tuple[int, int, int, int] | None:
    """Find block boundaries in sorted timestamps, leaving a gap between blocks.

    Fast attacks can fit thousands of flows inside one gap, so cutting by row counts first
    could leave a block empty. Blocks are therefore placed one after another, and all are
    shrunk together until the test block keeps its share. Returns train end, validation
    start, validation end and test start, or None if the group is too small or too short.
    """
    count = len(ordered)
    test_share = 1 - settings.train_share - settings.validation_share
    for scale in np.arange(1.0, MIN_BLOCK_SCALE, -BLOCK_SCALE_STEP):
        train_end = int(count * settings.train_share * scale)
        validation_rows = int(count * settings.validation_share * scale)
        test_rows = int(count * test_share * scale)
        if min(train_end, validation_rows, test_rows) == 0:
            return None
        validation_start = int(np.searchsorted(ordered, ordered[train_end - 1] + gap, "right"))
        validation_end = validation_start + validation_rows
        if validation_end >= count:
            continue
        test_start = int(np.searchsorted(ordered, ordered[validation_end - 1] + gap, "right"))
        if count - test_start >= test_rows:
            return train_end, validation_start, validation_end, test_start
    return None


@dataclass(frozen=True)
class BlockResult:
    train: np.ndarray
    validation: np.ndarray
    test: np.ndarray
    purged: np.ndarray
    was_split: bool
    boundaries: dict[str, str]


def block_positions(
    timestamps: pd.Series, settings: SplitSettings, gap: pd.Timedelta
) -> BlockResult:
    """Cut one group's rows by time into train, validation, test and purged rows.

    Rows that share a timestamp can never land on both sides of a boundary. A group that
    cannot be split stays in training, and `was_split` reports this.
    """
    order = np.argsort(timestamps.to_numpy(), kind="stable")
    positions = timestamps.index.to_numpy()[order]
    ordered = timestamps.to_numpy()[order]
    blocks = locate_blocks(ordered, settings, gap.to_timedelta64())
    if blocks is None:
        empty = positions[:0]
        return BlockResult(positions, empty, empty, empty, False, {})

    train_end, validation_start, validation_end, test_start = blocks
    purged = np.concatenate(
        [positions[train_end:validation_start], positions[validation_end:test_start]]
    )
    boundaries = {
        "train_last": str(ordered[train_end - 1]),
        "validation_first": str(ordered[validation_start]),
        "validation_last": str(ordered[validation_end - 1]),
        "test_first": str(ordered[test_start]),
    }
    return BlockResult(
        positions[:train_end],
        positions[validation_start:validation_end],
        positions[test_start:],
        purged,
        True,
        boundaries,
    )


def build_time_blocked(frame: pd.DataFrame, settings: SplitSettings, gap_seconds: int) -> Split:
    """Cut each class by time, and benign traffic by time within each day.

    Groups use the dataset's original label, so an Attempted group stays beside its attack
    in time. This is chronological within a group, not across the whole week.
    """
    gap = pd.Timedelta(seconds=gap_seconds)
    timestamps = frame["timestamp_parsed"].reset_index(drop=True)
    group_keys = [frame["original_label"].to_numpy(), frame["day"].to_numpy()]
    parts: dict[str, list[np.ndarray]] = {TRAIN: [], VALIDATION: [], TEST: [], "purged": []}
    unsplit, records = [], []
    for key, group in timestamps.groupby(group_keys, sort=True):
        result = block_positions(group, settings, gap)
        parts[TRAIN].append(result.train)
        parts[VALIDATION].append(result.validation)
        parts[TEST].append(result.test)
        parts["purged"].append(result.purged)
        if not result.was_split:
            unsplit.append(f"{key[0]} ({key[1]}): {len(group)} rows")
        records.append(
            {
                "label": key[0],
                "day": key[1],
                "rows": len(group),
                "train": len(result.train),
                "validation": len(result.validation),
                "test": len(result.test),
                "purged": len(result.purged),
                "was_split": result.was_split,
                **result.boundaries,
            }
        )

    roles = {role: np.sort(np.concatenate(parts[role])) for role in (TRAIN, VALIDATION, TEST)}
    return Split(
        name=f"time_blocked_gap{gap_seconds}",
        purpose="Secondary estimate for known classes, later in time than their training flows.",
        tasks=(BINARY, MULTICLASS),
        roles=roles,
        excluded={"purged_by_gap": int(sum(len(part) for part in parts["purged"]))},
        limitations=(
            "Chronological within a class only, not across the week.",
            "Most classes have one attack run, so the test block continues the same run.",
        ),
        gap_seconds=gap_seconds,
        unsplit_groups=tuple(unsplit),
        block_records=tuple(records),
    )


def build_leave_family_out(frame: pd.DataFrame, base: Split, families: tuple[str, ...]) -> Split:
    """Remove attack families from training, then test whether their flows are flagged.

    Every flow of a held-out family leaves training and validation, including Attempted
    flows, which would otherwise teach the model that this traffic is benign. The test set
    is all confirmed flows of the family plus the benign test block.
    """
    known = set(frame["family"].dropna())
    unknown = sorted(set(families) - known)
    if unknown:
        raise InvalidSplitError(f"Unknown attack families: {unknown}")

    held_out = frame["family"].isin(families).to_numpy()
    is_attack = (frame["binary_target"] == 1).to_numpy()
    benign_test = base.roles[TEST][~is_attack[base.roles[TEST]] & ~held_out[base.roles[TEST]]]
    attack_test = np.flatnonzero(held_out & is_attack)
    other_attacks_in_test = base.roles[TEST][
        is_attack[base.roles[TEST]] & ~held_out[base.roles[TEST]]
    ]

    return Split(
        name="leave_out_" + "_and_".join(f.lower().replace(" ", "_") for f in families),
        purpose="Binary detection of attack families absent from training.",
        tasks=(BINARY,),
        roles={
            TRAIN: base.roles[TRAIN][~held_out[base.roles[TRAIN]]],
            VALIDATION: base.roles[VALIDATION][~held_out[base.roles[VALIDATION]]],
            TEST: np.sort(np.concatenate([benign_test, attack_test])),
        },
        excluded={
            "held_out_attempted_flows_unused": int((held_out & ~is_attack).sum()),
            "other_attacks_left_out_of_test": len(other_attacks_in_test),
        },
        limitations=("Binary only: a model cannot name a family it never saw.",),
        gap_seconds=base.gap_seconds,
        held_out_families=tuple(families),
    )


def attack_families(frame: pd.DataFrame) -> list[str]:
    """Return families with at least one flow counted as an attack."""
    attacks = frame[frame["binary_target"] == 1]
    return sorted(attacks["family"].dropna().unique())


def role_labels(frame: pd.DataFrame, positions: np.ndarray) -> dict[str, int]:
    """Count analysis labels among some rows."""
    return frame["analysis_label"].iloc[positions].value_counts().to_dict()


def benign_count(frame: pd.DataFrame, positions: np.ndarray) -> int:
    return int((frame["analysis_label"].iloc[positions] == BENIGN_LABEL).sum())
