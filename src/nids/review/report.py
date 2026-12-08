"""Write the generated v2 result tables. M5's generated tables are never touched."""

from collections import defaultdict
from pathlib import Path

import numpy as np

from nids.review.common import read_json

POINT = "fpr_0.01"
STRICT_POINT = "fpr_0.001"
TCP_MEASURE = "m5_historical_tcp_fpr"
PROVISIONAL_TARGET = 0.01
SUB_ROWS = (
    ("reverse_flows", "Reverse"),
    ("lookalike_flows", "Lookalike, Friday subset of the whole-week count"),
)
REPORTED_SPLITS = ("friday_calibrated", "friday_holdout", "time_blocked_gap120", "random")
REPORTED_MODELS = (
    "majority_class",
    "single_feature",
    "logistic_regression",
    "random_forest",
    "hist_gradient_boosting",
    "isolation_forest",
)
PROTOCOL_NAMES = ("tcp", "udp", "icmp", "other")
INTRODUCTION = """# Milestone 5 Scoring v2 Result Tables

**Generated file: do not edit.** Created by the `report` stage of `nids.review.run`.

These tables are a separate version. M5's original results are preserved in `results/m5/` and
`docs/m5_result_tables.md`. Friday is development and diagnostic data. The 1% target is a
provisional project target, pending verification against the instructor's guideline and the
approved proposal.

Rates are means over seeds, with standard deviation when there is more than one seed.

- **Dataset-labelled Benign FPR:** flagged / dataset-labelled benign.
- **Attempted/Ambiguous alert rate:** flagged / attempted flows.
- **Combined non-attack alert rate:** flagged / (dataset-labelled benign + attempted). This equals
  M5's "FPR overall" under the primary policy, and it is not a conventional FPR.
- **Overall alert rate:** flagged / all flows. This depends on how many attacks the data holds.
- **TCP-specific FPR:** flagged / dataset-labelled benign TCP flows. M5's TCP figure is the TCP
  combined non-attack alert rate, which also counts Attempted flows.

Category names describe dataset labels only. No PCAP was inspected.

Lookalike scope: 1,129 is the whole-week count, and 130 is its Friday subset. Friday sub-rows show
130, and those flows stay under Dataset-labelled Benign. All 644 reverse flows are on Friday.
Training labels did not change.

Coverage: the second reproducibility gate tested 33 of 287 jobs, including all 23 Logistic
Regression jobs. All 276 binary jobs reproduced identically across two full v2 runs. The 11
multiclass jobs were not rescored.
"""


def load_jobs(folder: Path) -> list[dict]:
    return [read_json(path) for path in sorted(folder.glob("*.json"))]


def group_key(job: dict) -> tuple:
    return (job["experiment"], job["scenario"], job["split"], job["model"], job["feature_set"])


def grouped(records: list[dict]) -> dict[tuple, list[dict]]:
    groups = defaultdict(list)
    for record in records:
        groups[group_key(record["job"])].append(record)
    return groups


def spread(values: list, digits: int = 5) -> str:
    known = [value for value in values if value is not None]
    if not known:
        return "n/a"
    text = f"{np.mean(known):.{digits}f}"
    return f"{text} ± {np.std(known, ddof=1):.{digits}f}" if len(known) > 1 else text


def table(headers: list[str], rows: list[list]) -> str:
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    lines += ["| " + " | ".join(str(cell) for cell in row) + " |" for row in rows]
    return "\n".join(lines)


def rates(records: list[dict], point: str, measure: str) -> list:
    return [r["operating_points"][point][measure]["rate"] for r in records]


def headline_table(groups: dict, experiment: str = "core", point: str = POINT) -> str:
    rows = []
    for split in REPORTED_SPLITS:
        for model in REPORTED_MODELS:
            items = groups.get((experiment, "primary", split, model, "primary"))
            if not items:
                continue
            tied = [
                sum(r["operating_points"][point]["flows_tied_with_threshold"].values())
                for r in items
            ]
            rows.append(
                [
                    split,
                    model,
                    len(items),
                    spread(rates(items, point, "dataset_labelled_benign_fpr")),
                    spread(rates(items, point, "attempted_alert_rate"), 4),
                    spread(rates(items, point, "combined_non_attack_alert_rate")),
                    spread(rates(items, point, "overall_alert_rate"), 4),
                    spread(rates(items, point, "dataset_labelled_attack_recall"), 4),
                    max(tied),
                ]
            )
    return table(
        [
            "Split",
            "Model",
            "Seeds",
            "Dataset-labelled Benign FPR",
            "Attempted/Ambiguous alert rate",
            "Combined non-attack alert rate",
            "Overall alert rate",
            "Dataset-labelled Attack recall",
            "Most flows tied with threshold",
        ],
        rows,
    )


def rate_and_seeds(rates: list[float]) -> str:
    """Show the mean with how many seeds reached the target, because the mean can hide a split."""
    reached = sum(rate <= PROVISIONAL_TARGET for rate in rates)
    return f"{np.mean(rates):.3%} ({reached} of {len(rates)})"


def target_table(groups: dict) -> str:
    rows = []
    for split in REPORTED_SPLITS[:3]:
        for model in REPORTED_MODELS[2:]:
            items = groups.get(("core", "primary", split, model, "primary"))
            if not items:
                continue
            points = [r["operating_points"][POINT] for r in items]
            tcp = [point["protocols"]["tcp"] for point in points]
            rows.append(
                [
                    split,
                    model,
                    rate_and_seeds([p["combined_non_attack_alert_rate"]["rate"] for p in points]),
                    rate_and_seeds([p["dataset_labelled_benign_fpr"]["rate"] for p in points]),
                    rate_and_seeds([t["dataset_labelled_benign_fpr"]["rate"] for t in tcp]),
                    rate_and_seeds([t["combined_non_attack_alert_rate"]["rate"] for t in tcp]),
                ]
            )
    return table(
        [
            "Split",
            "Model",
            "Combined non-attack alert rate",
            "Dataset-labelled Benign FPR",
            "TCP-specific FPR",
            "TCP combined non-attack alert rate (M5's TCP figure)",
        ],
        rows,
    )


def lookalike_table(scope: dict) -> str:
    labels = {
        "two_dominant_patterns": "Two dominant patterns, excluding Attempted (M3, v2 sub-rows)",
        "any_shared_pattern": "Any pattern shared with scans, excluding Attempted (M3)",
        "any_shared_pattern_with_attempted": "Any shared pattern, including Attempted (M4 and M5)",
    }
    rows = [
        [label, f"{scope[name]['whole_week']:,} (week)", f"{scope[name]['friday_test_rows']:,}"]
        for name, label in labels.items()
    ]
    return table(["Definition", "Whole week", "Friday test rows"], rows)


def low_confidence_note(benign: dict, recall: dict) -> str:
    """Name which rate rests on too few flows. A group with no flows has no rate to doubt."""
    notes = [
        name
        for name, item in (("FPR", benign), ("recall", recall))
        if item["flows"] and item["low_confidence"]
    ]
    return f"LOW: {', '.join(notes)}" if notes else ""


def protocol_table(groups: dict) -> str:
    rows = []
    for split in REPORTED_SPLITS:
        for model in REPORTED_MODELS[2:]:
            items = groups.get(("core", "primary", split, model, "primary"))
            if not items:
                continue
            for name in PROTOCOL_NAMES:
                entries = [r["operating_points"][POINT]["protocols"][name] for r in items]
                if entries[0]["flows"] == 0:
                    continue
                benign = [e["dataset_labelled_benign_fpr"] for e in entries]
                attempted = [e["attempted_alert_rate"] for e in entries]
                recall = [e["dataset_labelled_attack_recall"] for e in entries]
                rows.append(
                    [
                        split,
                        model,
                        name.upper(),
                        f"{benign[0]['flows']:,}",
                        low_confidence_note(benign[0], recall[0]),
                        spread([e["rate"] for e in benign]),
                        f"{attempted[0]['flows']:,}",
                        spread([e["rate"] for e in attempted], 4),
                        f"{recall[0]['flows']:,}",
                        spread([e["rate"] for e in recall], 4),
                    ]
                )
    return table(
        [
            "Split",
            "Model",
            "Protocol",
            "Dataset-labelled Benign flows",
            "Confidence",
            "Dataset-labelled Benign FPR",
            "Attempted flows",
            "Attempted/Ambiguous alert rate",
            "Dataset-labelled Attack flows",
            "Recall",
        ],
        rows,
    )


def sub_row_table(groups: dict) -> str:
    rows = []
    for split in ("friday_calibrated", "friday_holdout"):
        for model in REPORTED_MODELS[2:]:
            items = groups.get(("core", "primary", split, model, "primary"))
            if not items:
                continue
            for name, label in SUB_ROWS:
                entries = [r["operating_points"][POINT]["sub_rows"][name] for r in items]
                rows.append(
                    [
                        split,
                        model,
                        label,
                        f"{entries[0]['flows']:,}",
                        " / ".join(f"{e['flagged']:,}" for e in entries),
                        spread([e["rate"] for e in entries], 4),
                    ]
                )
    return table(["Split", "Model", "Sub-row", "Flows", "Flagged, by seed", "Flagged share"], rows)


def portscan_table(groups: dict, point: str) -> str:
    rows = []
    for key in sorted(groups):
        experiment, scenario, split, model, features = key
        if scenario != "primary" or model in ("majority_class",):
            continue
        status = [r["operating_points"][point].get("portscan_status") for r in groups[key]]
        status = [item for item in status if item]
        if not status:
            continue
        exceeded = sorted({m for item in status for m in item["measures_exceeding_budget"]})
        rows.append(
            [
                experiment,
                split,
                model,
                features,
                f"{status[0]['portscan_flows']:,}",
                spread([s["portscan_recall"] for s in status], 4),
                spread([s["portscan_recall_threshold_x10"] for s in status], 4),
                f"{sum(s['experimental'] for s in status)} of {len(status)}",
                ", ".join(exceeded) or "none",
                f"{sum(s['recall_more_than_halved_at_threshold_x10'] for s in status)} of "
                f"{len(status)}",
                "yes" if any(s["threshold_x10_at_or_above_score_ceiling"] for s in status) else "",
            ]
        )
    return table(
        [
            "Experiment",
            "Split",
            "Model",
            "Features",
            "Portscan flows",
            "Recall",
            "Recall, threshold x10",
            "Seeds experimental",
            "Measures over budget",
            "Seeds with recall halved",
            "Threshold x10 reaches score ceiling",
        ],
        rows,
    )


def rule_counts(status: list[dict]) -> list[int]:
    """Count which condition of the reporting rule fired, one entry per job."""
    budget = [bool(s["measures_exceeding_budget"]) for s in status]
    recall = [s["recall_more_than_halved_at_threshold_x10"] for s in status]
    ceiling = [s["threshold_x10_at_or_above_score_ceiling"] for s in status]
    pairs = list(zip(budget, recall, strict=True))
    return [
        len(status),
        sum(s["experimental"] for s in status),
        sum(b and not r for b, r in pairs),
        sum(r and not b for b, r in pairs),
        sum(b and r for b, r in pairs),
        sum(s["measures_exceeding_budget"] == [TCP_MEASURE] for s in status),
        sum(r and c for r, c in zip(recall, ceiling, strict=True)),
        sum(r and not c for r, c in zip(recall, ceiling, strict=True)),
    ]


def rule_summary_table(groups: dict) -> str:
    rows = []
    for point, label in ((POINT, "1%"), (STRICT_POINT, "0.1%")):
        status = [
            item
            for key, records in groups.items()
            if key[1] == "primary" and key[3] != "majority_class"
            for item in (r["operating_points"][point].get("portscan_status") for r in records)
            if item
        ]
        rows.append([label, *rule_counts(status)])
    return table(
        [
            "Target",
            "Jobs",
            "Experimental",
            "Budget only",
            "Recall only",
            "Both",
            "Over budget on the TCP measure alone",
            "Recall halved, x10 at score ceiling",
            "Recall halved, x10 below ceiling",
        ],
        rows,
    )


def scenario_table(groups: dict) -> str:
    rows = []
    for key in sorted(groups):
        experiment, scenario, split, model, features = key
        if experiment not in ("core", "attempted_sensitivity") or features != "primary":
            continue
        if split not in ("friday_calibrated", "time_blocked_gap120"):
            continue
        if model not in ("random_forest", "hist_gradient_boosting", "logistic_regression"):
            continue
        items = groups[key]
        rows.append(
            [
                split,
                scenario,
                model,
                spread(rates(items, POINT, "dataset_labelled_benign_fpr")),
                spread(rates(items, POINT, "attempted_alert_rate"), 4),
                spread(rates(items, POINT, "combined_non_attack_alert_rate")),
                spread(rates(items, POINT, "dataset_labelled_attack_recall"), 4),
            ]
        )
    return table(
        [
            "Split",
            "Training scenario",
            "Model",
            "Dataset-labelled Benign FPR",
            "Attempted/Ambiguous alert rate",
            "Combined non-attack alert rate",
            "Dataset-labelled Attack recall",
        ],
        rows,
    )


def comparison_table(comparison: dict) -> str:
    rows = []
    for key in comparison["jobs_changed_from_m5"]:
        item = comparison["details"][key]
        rows.append(
            [
                key.replace("__binary", ""),
                f"{item['m5_false_positives']:,}",
                f"{item['v2_false_positives']:,}",
                f"{item['m5_true_positives']:,}",
                f"{item['v2_true_positives']:,}",
                "yes" if item["within_m5_tie_bounds"] else "NO",
            ]
        )
    return table(["Job", "M5 FP", "v2 FP", "M5 TP", "v2 TP", "Within M5 tie bounds"], rows)


def all_points_table(comparison: dict) -> str:
    rows = [
        [
            item["job"].replace("__binary", ""),
            item["operating_point"],
            f"{item['m5_false_positives']:,}",
            f"{item['v2_false_positives']:,}",
            " to ".join(f"{n:,}" for n in item["bounds_at_v2_threshold"]["false_positives"]),
            "yes" if item["m5_within_bounds"] else "NO",
        ]
        for item in comparison["changes"]
    ]
    return table(["Job", "Point", "M5 FP", "v2 FP", "`>` to `>=` at v2 threshold", "Tie"], rows)


def write_report(v2: Path, docs: Path) -> None:
    records = load_jobs(v2 / "categories")
    if not records:
        raise OSError("No category results exist, so the v2 tables cannot be written.")
    groups = grouped(records)
    comparison = read_json(v2 / "comparison_to_m5.json")
    every_point = read_json(v2 / "all_points_comparison.json")
    parts = [
        INTRODUCTION,
        f"Jobs: {len(records)} binary jobs. Multiclass jobs were not rescored.",
        "## Headline rates, 1% provisional target",
        headline_table(groups),
        "## Headline rates, 0.1% provisional target",
        headline_table(groups, point=STRICT_POINT),
        "## Rates against the 1% provisional target",
        "Each cell gives the mean, then how many seeds were at or under 1%. These are separate "
        "measures, and no single one of them is the project's FPR. The target was not consistently "
        "achieved on Friday.",
        target_table(groups),
        "## Protocol-wise rates, 1% provisional target",
        protocol_table(groups),
        "## Sub-rows of Dataset-labelled Benign",
        sub_row_table(groups),
        "## Lookalike definitions and scope",
        "Milestones used three definitions. The M4 and M5 documents call the third one "
        '"lookalike benign". Use each number only with its own definition and scope.',
        lookalike_table(read_json(v2 / "lookalike_scope.json")),
        "## Training scenarios",
        scenario_table(groups),
        "## Portscan reporting rule: which condition fired",
        "Predeclared project reporting rule, not a general scientific definition. A row is "
        "experimental if a headline measure exceeds its budget, or if Portscan recall falls by "
        "more than half at ten times the threshold. Counts are jobs under the primary policy that "
        "hold Portscan flows, without the majority-class baseline.",
        "When ten times the threshold reaches 1.0, recall falls to zero by construction for "
        "scores that stop at 1.0, so that recall condition says little. Isolation Forest scores "
        "are not probabilities, and the rule was not designed around them.",
        "This rule is kept unchanged for reproducibility. It is a conservative experimental label, "
        "and it is not a reliable ranking mechanism. A row that passes it is not evidence of "
        "general-purpose scan detection.",
        rule_summary_table(groups),
        "## Portscan reporting status, 1% provisional target",
        portscan_table(groups, POINT),
        "## Portscan reporting status, 0.1% provisional target",
        portscan_table(groups, STRICT_POINT),
        "## Jobs whose counts changed from M5",
        f"{len(comparison['jobs_changed_from_m5'])} of {comparison['jobs']} jobs changed.",
        comparison_table(comparison),
        "## Changed counts at every operating point",
        f"{every_point['job_points_compared']} job and operating-point pairs compared. "
        "Each changed count is tested against the strict and inclusive counts at v2's own "
        "threshold, so flows tied with the threshold explain it only if it lies between them.",
        all_points_table(every_point),
    ]
    (docs / "m5_v2_result_tables.md").write_text("\n\n".join(parts) + "\n", encoding="utf-8")
