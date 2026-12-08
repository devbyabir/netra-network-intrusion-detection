"""Clean values and apply label policy.

Nothing in this file learns from data. Each rule looks at one row at a time, so it is safe
to run before splitting. Anything learned from data, such as a fill value, belongs in the
scikit-learn pipeline in `features.py`, where it is fitted on training data only.
"""

from dataclasses import dataclass

import numpy as np
import pandas as pd

from nids.data.policy import (
    ATTEMPTED_CATEGORY_SPECIFIC,
    ATTEMPTED_EXCLUDE,
    ATTEMPTED_RELABEL_BENIGN,
    Scenario,
)
from nids.data.schema import (
    ATTACK_FAMILIES,
    ATTACKER_ADDRESS,
    BENIGN_LABEL,
    FRIDAY_PORTSCAN_WINDOWS,
    SCAN_TARGET_ADDRESS,
    base_label,
    is_attempted,
)

# Protocols whose packets always carry a header of at least this many bytes. ICMP is left
# out because the flow tool reports zero header bytes for every ICMP flow.
MINIMUM_HEADER_BYTES = {6: 20, 17: 8}
RATE_COLUMNS = ("Flow Bytes/s", "Flow Packets/s")
HEADER_COLUMNS = (
    ("Fwd Header Length", "Total Fwd Packet"),
    ("Bwd Header Length", "Total Bwd packets"),
)


def impossible_header_mask(frame: pd.DataFrame, header: str, packets: str) -> pd.Series:
    """Find header lengths that are negative or too small for their packet count.

    The official labelling code stores these columns as int16, so totals above 32,767 wrap
    around. A wrapped value may be negative, or positive but impossibly small. Wrapped
    values that happen to land above the minimum cannot be detected.
    """
    minimum_per_packet = frame["Protocol"].map(MINIMUM_HEADER_BYTES).fillna(0)
    return (frame[header] < 0) | (frame[header] < minimum_per_packet * frame[packets])


def clean_values(frame: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Replace undefined or impossible values with missing, and count each change.

    Rows are kept. A missing value says "unknown", which is honest for a corrupted number,
    and some rows belong to very rare attacks.
    """
    cleaned = frame.copy()
    report = {}
    for column in RATE_COLUMNS:
        infinite = np.isinf(cleaned[column])
        report[f"{column}: infinite to missing"] = int(infinite.sum())
        cleaned.loc[infinite, column] = np.nan
    for header, packets in HEADER_COLUMNS:
        impossible = impossible_header_mask(cleaned, header, packets)
        report[f"{header}: impossible to missing"] = int(impossible.sum())
        cleaned[header] = cleaned[header].astype("float64").mask(impossible)
    return cleaned, report


def reverse_scan_flow_mask(frame: pd.DataFrame) -> pd.Series:
    """Flag target-to-attacker flows inside the Friday scan windows.

    These keep their dataset label. They are flagged because they may be scan replies whose
    direction was inverted, so a sensitivity analysis can leave them out of scoring.
    """
    window = pd.Series(False, index=frame.index)
    for start, end in FRIDAY_PORTSCAN_WINDOWS.values():
        window |= frame["timestamp_parsed"].between(
            pd.to_datetime(start, unit="ns"), pd.to_datetime(end, unit="ns")
        )
    return (
        window
        & (frame["day"] == "friday")
        & (frame["Src IP"] == SCAN_TARGET_ADDRESS)
        & (frame["Dst IP"] == ATTACKER_ADDRESS)
    )


def add_label_columns(frame: pd.DataFrame) -> pd.DataFrame:
    """Add analysis columns. The dataset's own `Label` is copied, never changed."""
    labelled = frame.copy()
    original = labelled["Label"].astype(str)
    labelled["original_label"] = original
    labelled["base_label"] = original.map(base_label)
    labelled["attempted"] = original.map(is_attempted)
    labelled["family"] = labelled["base_label"].map(ATTACK_FAMILIES)
    labelled["reverse_scan_flow"] = reverse_scan_flow_mask(labelled)
    return labelled


@dataclass(frozen=True)
class PreparedData:
    frame: pd.DataFrame
    report: dict


def attempted_flows_as_attack(frame: pd.DataFrame, scenario: Scenario) -> pd.Series:
    """Return the Attempted flows this scenario counts as attacks."""
    if scenario.attempted != ATTEMPTED_CATEGORY_SPECIFIC:
        return pd.Series(False, index=frame.index)
    return frame["attempted"] & frame["Attempted Category"].isin(scenario.attack_categories)


def apply_scenario(frame: pd.DataFrame, scenario: Scenario) -> PreparedData:
    """Assign targets under a scenario and report every row's outcome.

    Attempted flows never become a class of their own. `analysis_label` is what models
    see, and `original_label` always keeps what the dataset said.
    """
    data = frame
    set_aside = pd.Series(False, index=data.index)

    protocol_zero = data["Protocol"] == 0
    if scenario.protocol_zero == "exclude":
        set_aside |= protocol_zero
    attempted = data["attempted"]
    if scenario.attempted == ATTEMPTED_EXCLUDE:
        set_aside |= attempted

    kept = data[~set_aside].reset_index(drop=True)
    as_attack = attempted_flows_as_attack(kept, scenario)
    confirmed_attack = (kept["original_label"] != BENIGN_LABEL) & ~kept["attempted"]
    is_attack = confirmed_attack | as_attack

    kept = kept.assign(
        binary_target=is_attack.astype("int8"),
        analysis_label=kept["original_label"].where(confirmed_attack, BENIGN_LABEL),
        # Category-specific flows have no reliable class of their own, so they stay out of
        # multiclass entirely.
        multiclass_eligible=~as_attack,
    )
    kept.loc[as_attack, "analysis_label"] = kept.loc[as_attack, "base_label"]

    attempted_kept = kept[kept["attempted"]]
    report = {
        "scenario": scenario.name,
        "input_rows": len(data),
        "set_aside_protocol_zero": int(
            (protocol_zero & (scenario.protocol_zero == "exclude")).sum()
        ),
        "set_aside_attempted": int((attempted & (scenario.attempted == ATTEMPTED_EXCLUDE)).sum()),
        "rows": len(kept),
        "benign_target": int((kept["binary_target"] == 0).sum()),
        "attack_target": int((kept["binary_target"] == 1).sum()),
        "attempted_relabelled_benign": int((attempted_kept["binary_target"] == 0).sum()),
        "attempted_counted_as_attack": int((attempted_kept["binary_target"] == 1).sum()),
        "attempted_by_category_kept": {
            int(code): int(count)
            for code, count in attempted_kept["Attempted Category"].value_counts().items()
        },
    }
    return PreparedData(kept, report)


def verify_label_mapping(data: PreparedData, scenario: Scenario) -> None:
    """Fail if the mapping broke a rule that every later result depends on."""
    frame = data.frame
    if frame["analysis_label"].str.contains("Attempted").any():
        raise ValueError("An Attempted class was created.")
    if scenario.attempted == ATTEMPTED_RELABEL_BENIGN:
        wrong = frame["attempted"] & (frame["binary_target"] == 1)
        if wrong.any():
            raise ValueError("Attempted flows must be benign in this scenario.")
    if scenario.attempted == ATTEMPTED_EXCLUDE and frame["attempted"].any():
        raise ValueError("Attempted flows must be absent in this scenario.")
    if frame["binary_target"].isna().any():
        raise ValueError("A row has no target.")
