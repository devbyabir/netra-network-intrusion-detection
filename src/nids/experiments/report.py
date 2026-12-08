"""Generate Milestone 5 tables from saved results. Nothing here is typed by hand.

Every binary table shows overall, true-benign and TCP false-positive rates together.
"""

import json
from collections import defaultdict
from pathlib import Path
from statistics import mean

from nids.data.audit_report import table
from nids.evaluation.report import spread
from nids.experiments.runner import RunFolders

POINT = "fpr_0.01"
STRICT_POINT = "fpr_0.001"
MODEL_ORDER = (
    "majority_class",
    "single_feature",
    "logistic_regression",
    "random_forest",
    "hist_gradient_boosting",
    "isolation_forest",
)
BINARY_HEADERS = [
    "Split",
    "Scenario",
    "Features",
    "Model",
    "Seeds",
    "PR-AUC",
    "Precision",
    "Recall",
    "F1",
    "FPR overall",
    "FPR true benign",
    "FPR TCP",
]


def load_results(folders: RunFolders) -> list[dict]:
    return [
        json.loads(path.read_text(encoding="utf-8"))
        for path in sorted(folders.evaluation.glob("*.json"))
    ]


def grouped(results: list[dict], experiments: tuple[str, ...]) -> dict:
    groups = defaultdict(list)
    for result in results:
        job = result["job"]
        if job["experiment"] in experiments and job["task"] == "binary":
            key = (job["split"], job["scenario"], job["feature_set"], job["model"])
            groups[key].append(result)
    return groups


def sorted_keys(groups: dict) -> list[tuple]:
    return sorted(groups, key=lambda k: (k[0], k[1], k[2], MODEL_ORDER.index(k[3])))


def metric(result: dict, point: str, population: str, name: str):
    item = result["operating_points"][point]["populations"].get(population)
    return None if item is None else item[name]


def true_benign_fpr(result: dict, point: str) -> float | None:
    return result["operating_points"][point]["false_positives"]["true_benign"]["share"]


def binary_table(groups: dict, population: str = "all_flows", point: str = POINT) -> str:
    rows = []
    for key in sorted_keys(groups):
        results = groups[key]
        split, scenario, features, model = key
        rows.append(
            [
                split,
                scenario,
                features,
                model,
                len(results),
                spread([r["pr_auc"].get(population) for r in results]),
                spread([metric(r, point, population, "precision") for r in results]),
                spread([metric(r, point, population, "recall") for r in results]),
                spread([metric(r, point, population, "f1") for r in results]),
                spread([metric(r, point, population, "false_positive_rate") for r in results], 5),
                spread([true_benign_fpr(r, point) for r in results], 5),
                spread([metric(r, point, "tcp", "false_positive_rate") for r in results], 5),
            ]
        )
    return table(BINARY_HEADERS, rows)


def per_label_table(groups: dict, split: str, field: str = "per_label") -> str:
    keys = [k for k in sorted_keys(groups) if k[0] == split]
    labels = sorted(
        {
            label
            for key in keys
            for result in groups[key]
            for label in result["operating_points"][POINT][field]
        }
    )
    rows = []
    for label in labels:
        cells, flows, low = [], 0, False
        for key in keys:
            items = [r["operating_points"][POINT][field].get(label) for r in groups[key]]
            known = [item for item in items if item]
            if known:
                flows, low = known[0]["flows"], known[0]["low_confidence"]
            cells.append(spread([item["flagged_share"] for item in known], 3))
        rows.append([label, f"{flows:,}", "LOW" if low else "", *cells])
    return table(["Label", "Flows", "Confidence", *[k[3] for k in keys]], rows)


def confusion_table(groups: dict, seed: int = 42) -> str:
    rows = []
    for key in sorted_keys(groups):
        result = next((r for r in groups[key] if r["job"]["seed"] == seed), None)
        if result:
            item = result["operating_points"][POINT]["populations"]["all_flows"]
            rows.append(
                [
                    key[0],
                    key[3],
                    f"{item['true_positive']:,}",
                    f"{item['false_negative']:,}",
                    f"{item['false_positive']:,}",
                    f"{item['true_negative']:,}",
                ]
            )
    return table(["Split", "Model", "TP", "FN", "FP", "TN"], rows)


def portscan_table(groups: dict, label: str = "Portscan") -> str:
    """Portscan against benign flows, for every group that contains it."""
    rows = []
    for key in sorted_keys(groups):
        items = [
            r["operating_points"][POINT]["portscan_against_benign"].get(label) for r in groups[key]
        ]
        items = [item for item in items if item]
        if not items:
            continue
        rows.append(
            [
                key[0],
                key[2],
                key[3],
                len(items),
                spread([i["precision"] for i in items]),
                spread([i["recall"] for i in items]),
                spread([i["f1"] for i in items]),
                f"{mean(i['true_positive'] for i in items):,.0f}",
                f"{mean(i['false_negative'] for i in items):,.0f}",
                f"{mean(i['false_positive'] for i in items):,.0f}",
                f"{mean(i['true_negative'] for i in items):,.0f}",
            ]
        )
    headers = ["Split", "Features", "Model", "Seeds", "Precision", "Recall", "F1"]
    return table([*headers, "TP", "FN", "FP", "TN"], rows)


def leave_out_table(results: list[dict]) -> str:
    groups = grouped(results, ("leave_family_out",))
    rows = []
    for key in sorted_keys(groups):
        items = groups[key]
        point = items[0]["operating_points"][POINT]["populations"]["all_flows"]
        flows = point["true_positive"] + point["false_negative"]
        unseen = [metric(r, POINT, "unseen_pattern", "recall") for r in items]
        rows.append(
            [
                key[0].removeprefix("leave_out_"),
                key[3],
                len(items),
                f"{flows:,}",
                "LOW" if flows < 100 else "",
                spread([metric(r, POINT, "all_flows", "recall") for r in items]),
                point["recall_interval"]
                and f"{point['recall_interval'][0]:.3f}-{point['recall_interval'][1]:.3f}",
                spread(unseen),
                spread([r["pr_auc"]["all_flows"] for r in items]),
                spread([metric(r, POINT, "all_flows", "false_positive_rate") for r in items], 5),
                spread([true_benign_fpr(r, POINT) for r in items], 5),
                spread([metric(r, POINT, "tcp", "false_positive_rate") for r in items], 5),
            ]
        )
    headers = [
        "Held-out family",
        "Model",
        "Seeds",
        "Test attack flows",
        "Confidence",
        "Recall",
        "Interval (first seed)",
        "Recall, unseen patterns",
        "PR-AUC",
        "FPR overall",
        "FPR true benign",
        "FPR TCP",
    ]
    return table(headers, rows)


def selection_section(folders: RunFolders) -> str:
    rows = []
    for path in sorted(folders.selection.glob("binary__friday__*.json")):
        item = json.loads(path.read_text(encoding="utf-8"))
        for trial in item["trials"]:
            scores = {
                k: "n/a" if v is None else f"{v:.4f}" for k, v in trial["window_scores"].items()
            }
            chosen = "yes" if trial["params"] == item["chosen_params"] else ""
            grid = {
                k: v
                for k, v in trial["params"].items()
                if k in ("C", "max_depth", "max_iter", "max_samples")
            }
            rows.append(
                [item["model"], grid, *scores.values(), f"{trial['validation_score']:.4f}", chosen]
            )
    first = json.loads(next(folders.selection.glob("binary__friday__*.json")).read_text("utf-8"))
    windows = list(first["class_support"])
    stability = []
    for path in sorted(folders.selection.glob("binary__friday__*.json")):
        item = json.loads(path.read_text(encoding="utf-8"))
        stability.append(
            [item["model"], f"{item['windows_agreeing_with_choice']} of {item['window_count']}"]
        )
    support = []
    for window, item in first["class_support"].items():
        labels = sorted(set(item["validation"]) | set(item["train"]))
        for label in labels:
            support.append(
                [
                    window,
                    label,
                    f"{item['train'].get(label, 0):,}",
                    f"{item['validation'].get(label, 0):,}",
                ]
            )
    return "\n\n".join(
        [
            table(["Model", "Parameters", *windows, "Mean", "Chosen"], rows),
            "**Selection stability: windows agreeing with the final choice**",
            table(["Model", "Agreement"], stability),
            "**Class support per window**",
            table(["Window", "Label", "Train", "Validation"], support),
        ]
    )


def convergence_section(folders: RunFolders) -> str:
    rows = []
    for path in sorted(folders.fitted.glob("*logistic_regression*.json")):
        item = json.loads(path.read_text(encoding="utf-8"))
        job = item["job"]
        rows.append(
            [
                job["experiment"],
                job["scenario"],
                job["task"],
                job["split"],
                job["feature_set"],
                item["params"]["C"],
                item["fit_details"]["iterations"],
                item["fit_details"]["converged"],
                len(item["convergence_warnings"]),
            ]
        )
    return table(
        [
            "Experiment",
            "Scenario",
            "Task",
            "Split",
            "Features",
            "C",
            "Iterations",
            "Converged",
            "Warnings",
        ],
        rows,
    )


def calibration_section(results: list[dict]) -> str:
    methods = sorted({(r["job"]["split"], r["calibration_method"]) for r in results})
    return table(["Split", "Threshold calibration"], [list(item) for item in methods])


def multiclass_section(results: list[dict]) -> str:
    groups = defaultdict(list)
    for result in results:
        if result["job"]["task"] == "multiclass":
            groups[result["job"]["model"]].append(result)
    models = sorted(groups, key=MODEL_ORDER.index)
    comparison = [
        [
            model,
            len(groups[model]),
            spread([r["macro_f1"] for r in groups[model]]),
            spread([r["macro_f1_attacks_only"] for r in groups[model]]),
            spread([r["balanced_accuracy"] for r in groups[model]]),
        ]
        for model in models
    ]
    classes = groups[models[0]][0]["classes"]
    per_class = []
    for label in classes:
        first = groups[models[0]][0]["per_class"][label]
        per_class.append(
            [label, f"{first['flows']:,}", "LOW" if first["low_confidence"] else ""]
            + [
                f"{spread([r['per_class'][label]['precision'] for r in groups[m]], 3)} / "
                f"{spread([r['per_class'][label]['recall'] for r in groups[m]], 3)}"
                for m in models
            ]
        )
    return "\n\n".join(
        [
            table(["Model", "Seeds", "Macro F1", "Attacks only", "Balanced accuracy"], comparison),
            table(["Class", "Flows", "Confidence", *[f"{m} (P / R)" for m in models]], per_class),
        ]
    )


def analysis_section(folders: RunFolders) -> str:
    path = folders.root / "analysis.json"
    if not path.exists():
        return "Not run."
    analysis = json.loads(path.read_text(encoding="utf-8"))
    recon = analysis["portscan_reconciliation"]
    rows = []
    for name, item in recon["models"].items():
        unseen = item["recall_on_unseen_pattern"]
        rows.append(
            [
                name,
                f"{item['threshold']:.5f}",
                f"{item['median_score']:.4f}",
                f"{item['recall']['share']:.4f}",
                f"{unseen['flagged']:,} of {unseen['flows']:,}",
            ]
        )
    timing = [
        [name, *[f"{value:.4f}" for value in item.values()]]
        for name, item in analysis["timing_perturbation"].items()
    ]
    factors = list(next(iter(analysis["timing_perturbation"].values())))
    parts = [
        "**Portscan reconciliation**",
        f"Exposure: `{recon['training_exposure']}`",
        f"Pattern exposure: `{recon['pattern_exposure']}`",
        table(["Model", "Threshold", "Median score", "Recall", "Flagged, unseen patterns"], rows),
        "**Stretching Portscan timing (recall by factor)**",
        table(["Split and model", *[f"x{f}" for f in factors]], timing),
        "**Threshold spread across seeds**",
        f"`{analysis['threshold_spread']}`",
        "**Attempted probe (flagged share by category)**",
        table(
            ["Split, scenario, model", "Category", "Flows", "Flagged"],
            [
                [name, code, f"{v['flows']:,}", f"{v['share']:.3f}"]
                for name, item in analysis["attempted_probe"].items()
                for code, v in item.items()
            ],
        ),
        "**True-benign FPR by Friday hour (UTC)**",
    ]
    hours = analysis["false_positives_by_hour"]
    first = next(iter(hours.values()))
    parts.append(
        table(
            ["Hour", "Benign flows", *hours],
            [
                [hour, f"{first[hour]['benign_flows']:,}"]
                + [f"{hours[m][hour]['fpr']:.5f}" for m in hours]
                for hour in first
            ],
        )
    )
    parts.append("**SHAP: timing share of attribution, and top features**")
    shap_rows = []
    for name, groups in analysis["shap"].items():
        if name == "shap_version":
            continue
        for group, item in groups.items():
            top = ", ".join(list(item["top_features"])[:4])
            shap_rows.append(
                [name, group, item["rows"], f"{item['timing_share_of_attribution']:.3f}", top]
            )
    parts.append(f"SHAP version: {analysis['shap']['shap_version']}.")
    parts.append(table(["Model", "Group", "Rows", "Timing share", "Top features"], shap_rows))
    return "\n\n".join(parts)


def write_report(folders: RunFolders, docs: Path) -> None:
    results = load_results(folders)
    core = grouped(results, ("core",))
    friday = {k: v for k, v in core.items() if k[0] == "friday_calibrated"}
    unseen = {k: v for k, v in core.items() if k[0] == "friday_holdout"}
    blocked = {k: v for k, v in core.items() if k[0] == "time_blocked_gap120"}
    portscan_groups = grouped(results, ("core", "protocol_ablation", "feature_ablation"))
    parts = [
        "# Milestone 5 Result Tables",
        "**Generated file: do not edit.** Created by the `report` stage of `nids.experiments.run`.",
        f"Results: {len(results)} evaluations. Mean ± standard deviation across seeds.",
        "`LOW` marks fewer than 100 evaluation flows. Treat those rates as indicative only.",
        "In every binary table, `FPR overall` belongs to the population the table names. "
        "`FPR true benign` and `FPR TCP` are always whole-test-set values, repeated for "
        "reference, so they do not change between subset tables.",
        "## Threshold calibration by split",
        calibration_section(results),
        "## Parameter selection across chronological windows",
        selection_section(folders),
        "## Logistic Regression convergence",
        convergence_section(folders),
        "## Core binary results, all flows",
        binary_table(core),
        "## Core binary results, TCP flows",
        binary_table(core, "tcp"),
        "## Core binary results, unseen patterns",
        binary_table(core, "unseen_pattern"),
        "## Core binary results, excluding reverse scan flows",
        binary_table(core, "excluding_reverse_scan_flows"),
        "## Core binary results, excluding Attempted flows",
        binary_table(core, "excluding_attempted"),
        "## Core binary results at the strict budget",
        binary_table(core, point=STRICT_POINT),
        "## Core confusion counts, seed 42",
        confusion_table(core),
        "## Flagged share by label: friday_calibrated",
        per_label_table(friday, "friday_calibrated"),
        "## Flagged share by label: friday_holdout (no scans in training)",
        per_label_table(unseen, "friday_holdout"),
        "## Flagged share by label: time_blocked_gap120",
        per_label_table(blocked, "time_blocked_gap120"),
        "## Multiclass",
        multiclass_section(results),
        "## Gap sensitivity",
        binary_table(grouped(results, ("gap_sensitivity",))),
        "## Protocol ablation, all flows",
        binary_table(grouped(results, ("core", "protocol_ablation"))),
        "## Protocol ablation, UDP flows",
        binary_table(grouped(results, ("core", "protocol_ablation")), "udp"),
        "## Feature ablation",
        binary_table(grouped(results, ("core", "feature_ablation"))),
        "## Attempted label sensitivity, all flows",
        binary_table(grouped(results, ("core", "attempted_sensitivity"))),
        "## Attempted label sensitivity, common population without Attempted flows",
        binary_table(grouped(results, ("core", "attempted_sensitivity")), "excluding_attempted"),
        "## Protocol 0 sensitivity",
        binary_table(grouped(results, ("core", "protocol_zero_sensitivity"))),
        "## Leave one family out",
        leave_out_table(results),
        "## Portscan against benign flows",
        portscan_table(portscan_groups),
        "## Infiltration - Portscan against benign flows",
        portscan_table(portscan_groups, "Infiltration - Portscan"),
        "## Analyses",
        analysis_section(folders),
    ]
    (docs / "m5_result_tables.md").write_text("\n\n".join(parts) + "\n", encoding="utf-8")
    print(f"Wrote m5_result_tables.md from {len(results)} evaluations.")
