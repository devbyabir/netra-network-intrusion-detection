"""What the dataset's columns and labels mean, in one shared place.

Audit, preprocessing, training and inference all import from here, so they cannot
disagree about which columns are identifiers or which labels are attacks.
"""

FEATURE_SCHEMA_VERSION = "cicids2017-improved-v1"

# File order is chronological, and each file is one capture day.
DAY_DATES = {
    "monday": "2017-07-03",
    "tuesday": "2017-07-04",
    "wednesday": "2017-07-05",
    "thursday": "2017-07-06",
    "friday": "2017-07-07",
}

EXPECTED_COLUMNS = (
    "id",
    "Flow ID",
    "Src IP",
    "Src Port",
    "Dst IP",
    "Dst Port",
    "Protocol",
    "Timestamp",
    "Flow Duration",
    "Total Fwd Packet",
    "Total Bwd packets",
    "Total Length of Fwd Packet",
    "Total Length of Bwd Packet",
    "Fwd Packet Length Max",
    "Fwd Packet Length Min",
    "Fwd Packet Length Mean",
    "Fwd Packet Length Std",
    "Bwd Packet Length Max",
    "Bwd Packet Length Min",
    "Bwd Packet Length Mean",
    "Bwd Packet Length Std",
    "Flow Bytes/s",
    "Flow Packets/s",
    "Flow IAT Mean",
    "Flow IAT Std",
    "Flow IAT Max",
    "Flow IAT Min",
    "Fwd IAT Total",
    "Fwd IAT Mean",
    "Fwd IAT Std",
    "Fwd IAT Max",
    "Fwd IAT Min",
    "Bwd IAT Total",
    "Bwd IAT Mean",
    "Bwd IAT Std",
    "Bwd IAT Max",
    "Bwd IAT Min",
    "Fwd PSH Flags",
    "Bwd PSH Flags",
    "Fwd URG Flags",
    "Bwd URG Flags",
    "Fwd RST Flags",
    "Bwd RST Flags",
    "Fwd Header Length",
    "Bwd Header Length",
    "Fwd Packets/s",
    "Bwd Packets/s",
    "Packet Length Min",
    "Packet Length Max",
    "Packet Length Mean",
    "Packet Length Std",
    "Packet Length Variance",
    "FIN Flag Count",
    "SYN Flag Count",
    "RST Flag Count",
    "PSH Flag Count",
    "ACK Flag Count",
    "URG Flag Count",
    "CWR Flag Count",
    "ECE Flag Count",
    "Down/Up Ratio",
    "Average Packet Size",
    "Fwd Segment Size Avg",
    "Bwd Segment Size Avg",
    "Fwd Bytes/Bulk Avg",
    "Fwd Packet/Bulk Avg",
    "Fwd Bulk Rate Avg",
    "Bwd Bytes/Bulk Avg",
    "Bwd Packet/Bulk Avg",
    "Bwd Bulk Rate Avg",
    "Subflow Fwd Packets",
    "Subflow Fwd Bytes",
    "Subflow Bwd Packets",
    "Subflow Bwd Bytes",
    "FWD Init Win Bytes",
    "Bwd Init Win Bytes",
    "Fwd Act Data Pkts",
    "Fwd Seg Size Min",
    "Active Mean",
    "Active Std",
    "Active Max",
    "Active Min",
    "Idle Mean",
    "Idle Std",
    "Idle Max",
    "Idle Min",
    "ICMP Code",
    "ICMP Type",
    "Total TCP Flow Time",
    "Label",
    "Attempted Category",
)

# These name a specific host, connection or moment. The dataset's labels were assigned
# using IPs, ports and time windows, so a model given these could learn the labelling
# rule instead of attack behaviour.
IDENTIFIER_COLUMNS = ("id", "Flow ID", "Src IP", "Src Port", "Dst IP", "Timestamp")

# These are the answer, or are derived from it.
TARGET_COLUMNS = ("Label", "Attempted Category")

BENIGN_LABEL = "BENIGN"
ATTEMPTED_SUFFIX = " - Attempted"
NOT_ATTEMPTED = -1

# Category meanings, from the dataset authors' documentation pages.
ATTEMPTED_CATEGORIES = {
    0: "No payload sent by attacker",
    1: "Port/System closed",
    2: "Attack Startup/Teardown Artefact",
    3: "No malicious payload",
    4: "Attack Artefact",
    5: "Attack Implemented Incorrectly",
    6: "Target System Unresponsive",
}

# The published Friday Portscan rule. Limits are nanoseconds since the epoch (UTC), copied
# from the authors' labelling notebook. See docs/label_review.md.
ATTACKER_ADDRESS = "172.16.0.1"
SCAN_TARGET_ADDRESS = "192.168.10.50"
FRIDAY_PORTSCAN_WINDOWS = {
    "round 1": (1499446532117090000, 1499447948582083000),
    "round 2": (1499449905450532000, 1499451841699238000),
}

# Fine-grained label -> attack family, used for leave-one-family-out experiments.
ATTACK_FAMILIES = {
    "FTP-Patator": "Brute Force",
    "SSH-Patator": "Brute Force",
    "DoS Hulk": "DoS",
    "DoS GoldenEye": "DoS",
    "DoS Slowloris": "DoS",
    "DoS Slowhttptest": "DoS",
    "Heartbleed": "Heartbleed",
    "Web Attack - Brute Force": "Web Attack",
    "Web Attack - XSS": "Web Attack",
    "Web Attack - SQL Injection": "Web Attack",
    "Infiltration": "Infiltration",
    "Infiltration - Portscan": "Portscan",
    "Portscan": "Portscan",
    "Botnet": "Botnet",
    "DDoS": "DDoS",
}


def base_label(label: str) -> str:
    """Return the label without its Attempted suffix."""
    return label.removesuffix(ATTEMPTED_SUFFIX)


def is_attempted(label: str) -> bool:
    return label.endswith(ATTEMPTED_SUFFIX)


def feature_columns() -> list[str]:
    """Return every column that is neither an identifier nor the target."""
    excluded = set(IDENTIFIER_COLUMNS) | set(TARGET_COLUMNS)
    return [column for column in EXPECTED_COLUMNS if column not in excluded]


def timing_columns() -> list[str]:
    """Return features that depend on exact timing, which varies between repeats of a flow."""
    markers = ("Duration", "IAT", "/s", "Active", "Idle", "Rate", "Flow Time")
    return [c for c in feature_columns() if any(marker in c for marker in markers)]
