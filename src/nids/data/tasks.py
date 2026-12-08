"""Define the binary and multiclass tasks.

They are separate tasks with separate targets. A class can only be scored in multiclass if
the split gives it enough test flows, and every exclusion is recorded.
"""

from dataclasses import dataclass

import numpy as np
import pandas as pd

from nids.data.schema import BENIGN_LABEL
from nids.data.splits import MULTICLASS, TEST, TRAIN, VALIDATION, Split, require_task

BINARY_TARGET = "binary_target"
MULTICLASS_TARGET = "analysis_label"


@dataclass(frozen=True)
class MulticlassPlan:
    """Which classes can be scored under a split, and why the others cannot."""

    included: tuple[str, ...]
    excluded: dict[str, dict]
    min_test_flows: int
    low_confidence: tuple[str, ...] = ()


def plan_multiclass(
    frame: pd.DataFrame, split: Split, min_test_flows: int, low_confidence_flows: int = 100
) -> MulticlassPlan:
    """Decide class eligibility from row counts alone, before any model exists."""
    require_task(split, MULTICLASS)
    eligible = frame["multiclass_eligible"].to_numpy()
    counts = {}
    for role in (TRAIN, VALIDATION, TEST):
        positions = split.roles[role]
        labels = frame["analysis_label"].iloc[positions[eligible[positions]]]
        counts[role] = labels.value_counts()

    included, excluded, low_confidence = [], {}, []
    for label in sorted(frame.loc[frame["binary_target"] == 1, "analysis_label"].unique()):
        flows = {role: int(counts[role].get(label, 0)) for role in counts}
        if flows[TEST] >= min_test_flows and flows[TRAIN] > 0 and flows[VALIDATION] > 0:
            included.append(label)
            if flows[TEST] < low_confidence_flows:
                low_confidence.append(label)
        else:
            excluded[label] = {
                **flows,
                "reason": f"Fewer than {min_test_flows} test flows, or an empty role.",
            }
    return MulticlassPlan(
        (BENIGN_LABEL, *included), excluded, min_test_flows, tuple(low_confidence)
    )


def multiclass_positions(
    frame: pd.DataFrame, positions: np.ndarray, plan: MulticlassPlan
) -> np.ndarray:
    """Keep only rows that belong to a scored class.

    Rows of excluded classes leave the multiclass task only. They stay in binary detection.
    """
    labels = frame["analysis_label"].iloc[positions]
    keep = (
        labels.isin(plan.included).to_numpy() & frame["multiclass_eligible"].to_numpy()[positions]
    )
    return positions[keep]
