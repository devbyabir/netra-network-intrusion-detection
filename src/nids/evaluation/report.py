"""Generate result tables from saved evaluations.

Every number in the output comes from saved JSON. Nothing here is typed by hand.
"""

import json
from collections import defaultdict
from statistics import mean, stdev

from nids.config import Config
from nids.data.audit_report import table
from nids.models.pipeline import RunPaths
from nids.models.settings import ModelSettings

MODEL_ORDER = (
    "majority_class",
    "single_feature",
    "logistic_regression",
    "random_forest",
    "hist_gradient_boosting",
    "isolation_forest",
)


def load_results(paths: RunPaths) -> list[dict]:
    return [
        json.loads(path.read_text(encoding="utf-8"))
        for path in sorted(paths.evaluation.glob("*.json"))
    ]


def spread(values: list[float | None], digits: int = 4) -> str:
    """Format mean and standard deviation across seeds. Undefined values stay visible."""
    known = [value for value in values if value is not None]
    if not known:
        return "n/a"
    if len(known) == 1:
        return f"{known[0]:.{digits}f}"
    return f"{mean(known):.{digits}f} ± {stdev(known):.{digits}f}"


def grouped(results: list[dict], task: str) -> dict[tuple[str, str, str], list[dict]]:
    groups = defaultdict(list)
    for result in results:
        experiment = result["experiment"]
        if experiment["task"] == task:
            key = (experiment["split"], experiment["variant"], experiment["model"])
            groups[key].append(result)
    return groups


def ordered_keys(groups: dict) -> list[tuple[str, str, str]]:
    return sorted(groups, key=lambda key: (key[0], key[1], MODEL_ORDER.index(key[2])))


def population_value(result: dict, point: str, population: str, metric: str):
    item = result["operating_points"][point]["populations"].get(population)
    return None if item is None else item[metric]


def binary_comparison(groups: dict, point: str, population: str) -> str:
    rows = []
    for key in ordered_keys(groups):
        results = groups[key]
        split, variant, model = key
        rows.append(
            [
                split,
                variant,
                model,
                len(results),
                spread([r["pr_auc"].get(population) for r in results]),
                spread([population_value(r, point, population, "precision") for r in results]),
                spread([population_value(r, point, population, "recall") for r in results]),
                spread([population_value(r, point, population, "f1") for r in results]),
                spread(
                    [
                        population_value(r, point, population, "false_positive_rate")
                        for r in results
                    ],
                    5,
                ),
            ]
        )
    headers = ["Split", "Fit", "Model", "Seeds", "PR-AUC", "Precision", "Recall", "F1", "FPR"]
    return table(headers, rows)


def base_rate_table(groups: dict, point: str, base_rates: list[float]) -> str:
    rows = []
    for key in ordered_keys(groups):
        results = groups[key]
        cells = []
        for rate in base_rates:
            values = [
                r["operating_points"][point]["populations"]["tcp"]["precision_at_base_rate"].get(
                    str(rate)
                )
                for r in results
            ]
            cells.append(spread(values))
        rows.append([key[0], key[1], key[2], *cells])
    headers = ["Split", "Fit", "Model", *[f"Precision at {r:.1%} attacks" for r in base_rates]]
    return "TCP flows only, seed mean.\n\n" + table(headers, rows)


def per_label_table(groups: dict, point: str, split: str, variant: str, field: str) -> str:
    keys = [k for k in ordered_keys(groups) if k[0] == split and k[1] == variant]
    labels = sorted(
        {
            label
            for key in keys
            for result in groups[key]
            for label in result["operating_points"][point][field]
        }
    )
    rows = []
    for label in labels:
        cells, flows, low = [], 0, False
        for key in keys:
            items = [r["operating_points"][point][field].get(label) for r in groups[key]]
            known = [item for item in items if item]
            if known:
                flows = known[0]["flows"]
                low = known[0]["low_confidence"]
            cells.append(spread([item["flagged_share"] for item in known], 3))
        rows.append([label, f"{flows:,}", "LOW" if low else "", *cells])
    headers = ["Label", "Flows", "Confidence", *[key[2] for key in keys]]
    return table(headers, rows)


def binary_confusion_table(groups: dict, point: str, seed: int) -> str:
    rows = []
    for key in ordered_keys(groups):
        result = next((r for r in groups[key] if r["experiment"]["seed"] == seed), None)
        if result is None:
            continue
        item = result["operating_points"][point]["populations"]["all_flows"]
        rows.append(
            [
                key[0],
                key[1],
                key[2],
                f"{item['true_positive']:,}",
                f"{item['false_negative']:,}",
                f"{item['false_positive']:,}",
                f"{item['true_negative']:,}",
            ]
        )
    return table(["Split", "Fit", "Model", "TP", "FN", "FP", "TN"], rows)


def false_positive_table(groups: dict, point: str, seed: int) -> str:
    rows = []
    for key in ordered_keys(groups):
        result = next((r for r in groups[key] if r["experiment"]["seed"] == seed), None)
        if result is None:
            continue
        item = result["operating_points"][point]["false_positives"]
        reverse = item["reverse_scan_flows"]
        rows.append(
            [
                key[0],
                key[1],
                key[2],
                f"{item['true_benign']['flagged']:,}",
                f"{item['attempted_relabelled_benign']['flagged']:,} of "
                f"{item['attempted_relabelled_benign']['flows']:,}",
                f"{reverse['flagged']:,} of {reverse['flows']:,}",
                item["by_protocol"],
                item["top_destination_ports"],
            ]
        )
    headers = [
        "Split",
        "Fit",
        "Model",
        "True benign flagged",
        "Attempted flagged",
        "Reverse flows flagged",
        "By protocol",
        "Top ports",
    ]
    return table(headers, rows)


def multiclass_comparison(groups: dict) -> str:
    rows = []
    for key in ordered_keys(groups):
        results = groups[key]
        rows.append(
            [
                key[0],
                key[2],
                len(results),
                spread([r["macro_f1"] for r in results]),
                spread([r["macro_f1_attacks_only"] for r in results]),
                spread([r["balanced_accuracy"] for r in results]),
            ]
        )
    headers = ["Split", "Model", "Seeds", "Macro F1", "Macro F1, attacks only", "Balanced accuracy"]
    return table(headers, rows)


def multiclass_per_class(groups: dict) -> str:
    keys = ordered_keys(groups)
    labels = groups[keys[0]][0]["classes"]
    rows = []
    for label in labels:
        first = groups[keys[0]][0]["per_class"][label]
        cells = [
            f"{spread([r['per_class'][label]['precision'] for r in groups[k]], 3)} / "
            f"{spread([r['per_class'][label]['recall'] for r in groups[k]], 3)}"
            for k in keys
        ]
        low = "LOW" if first["low_confidence"] else ""
        rows.append([label, f"{first['flows']:,}", low, *cells])
    headers = ["Class", "Flows", "Confidence", *[f"{k[2]} (P / R)" for k in keys]]
    return table(headers, rows)


def confusion_matrices(groups: dict, seed: int) -> str:
    sections = []
    for key in ordered_keys(groups):
        result = next((r for r in groups[key] if r["experiment"]["seed"] == seed), None)
        if result is None:
            continue
        classes = result["classes"]
        rows = [
            [classes[index], *[f"{value:,}" for value in row]]
            for index, row in enumerate(result["confusion_matrix"])
        ]
        sections.append(
            f"**{key[2]}, seed {seed}**\n\n" + table(["True \\ Predicted", *classes], rows)
        )
    return "\n\n".join(sections)


def selection_table(paths: RunPaths) -> str:
    rows = []
    for path in sorted(paths.selection.glob("*.json")):
        item = json.loads(path.read_text(encoding="utf-8"))
        scores = "; ".join(f"{trial['validation_score']:.4f}" for trial in item["trials"])
        grid = {
            k: v
            for k, v in item["chosen_params"].items()
            if k in ("C", "max_depth", "max_iter", "max_samples", "max_leaf_nodes")
        }
        rows.append(
            [item["task"], item["split"], item["model"], item["selection_metric"], scores, grid]
        )
    return table(["Task", "Split", "Model", "Metric", "Validation scores", "Chosen"], rows)


def fit_table(paths: RunPaths) -> str:
    rows = []
    for path in sorted(paths.fitted.glob("*.json")):
        item = json.loads(path.read_text(encoding="utf-8"))
        details = item["fit_details"]
        if details:
            experiment = item["experiment"]
            rows.append(
                [
                    experiment["task"],
                    experiment["split"],
                    experiment["model"],
                    experiment["variant"],
                    experiment["seed"],
                    details,
                ]
            )
    return table(["Task", "Split", "Model", "Fit", "Seed", "Details"], rows)


def portscan_section(paths: RunPaths) -> str:
    path = paths.root / "portscan_analysis.json"
    if not path.exists():
        return "Not run."
    analysis = json.loads(path.read_text(encoding="utf-8"))

    def row(name: str, item: dict) -> list:
        scan = item["portscan_vs_all_benign"]
        look = item["portscan_vs_lookalike_benign"]
        return [
            name,
            f"{scan['recall']:.4f}",
            f"{scan['false_positive_rate']:.5f}",
            f"{look['false_positive_rate']:.5f}"
            if look["false_positive_rate"] is not None
            else "n/a",
            f"{item['other_benign_false_positive_share']:.5f}",
            f"{item['reverse_scan_flows'].get('reverse flows', {}).get('flagged_share', 0):.3f}",
        ]

    models = table(
        [
            "Model and fit",
            "Portscan recall",
            "FPR, all benign",
            "FPR, lookalike benign",
            "FPR, other benign",
            "Reverse flows flagged",
        ],
        [row(name, item) for name, item in analysis["friday_models"].items()],
    )
    specific = []
    for name, item in analysis["friday_models"].items():
        scan = item["portscan_vs_all_benign"]
        precision = "n/a" if scan["precision"] is None else f"{scan['precision']:.4f}"
        specific.append(
            [
                name,
                precision,
                f"{scan['recall']:.4f}",
                f"{scan['f1']:.4f}",
                f"{scan['true_positive']:,}",
                f"{scan['false_negative']:,}",
                f"{scan['false_positive']:,}",
                f"{scan['true_negative']:,}",
            ]
        )
    windows = []
    for name, item in analysis["friday_models"].items():
        if name.startswith(("hist_gradient_boosting", "random_forest")):
            for window, value in item["by_published_scan_window"].items():
                windows.append(
                    [name, window, f"{value['flows']:,}", f"{value['flagged_share']:.4f}"]
                )
    ablation = [
        [
            name,
            item["features"],
            f"{item['pr_auc_portscan_vs_benign']:.4f}",
            f"{item['portscan_recall']:.4f}",
            f"{item['portscan_recall_no_scans_in_training']:.4f}",
            f"{item['benign_false_positive_rate']:.5f}",
            f"{item['lookalike_benign_false_positive_rate']:.5f}",
        ]
        for name, item in analysis["feature_group_ablation"].items()
    ]
    separation = analysis["lookalike_separation"]
    timing = analysis["timing"]
    multiclass = [
        [
            name,
            f"{item['metrics']['precision']:.4f}",
            f"{item['metrics']['recall']:.4f}",
            f"{item['metrics']['f1']:.4f}",
            item["predicted_as"],
        ]
        for name, item in analysis["time_blocked_multiclass"].items()
    ]
    blocked = [
        [name, label, f"{value['flows']:,}", f"{value['flagged_share']:.4f}"]
        for name, labels in analysis["time_blocked_binary"].items()
        for label, value in labels.items()
    ]
    top = analysis["top_features"]
    return "\n\n".join(
        [
            f"Budget: `{analysis['budget']}`. Seed: {analysis['seed']}.",
            "**Friday Portscan by model**",
            models,
            "**Friday Portscan against benign flows: precision, recall, F1 and confusion counts**",
            "Other attacks are left out, so these rows compare Portscan with benign flows only.",
            table(["Model and fit", "Precision", "Recall", "F1", "TP", "FN", "FP", "TN"], specific),
            "**Friday detection by published scan window**",
            table(["Model", "Window", "Flows", "Flagged share"], windows),
            "**Feature-group ablation (HistGradientBoosting, seed 42)**",
            table(
                [
                    "Group",
                    "Features",
                    "PR-AUC, Portscan vs benign",
                    "Portscan recall",
                    "Recall, no scans in training",
                    "FPR, all benign",
                    "FPR, lookalike benign",
                ],
                ablation,
            ),
            "**Single columns separating Portscan from lookalike benign flows**",
            f"Flows: {separation['flows']:,}, of which Portscan: {separation['portscan_flows']:,}.",
            table(
                ["Column", "Separation"],
                [[k, f"{v:.4f}"] for k, v in separation["top_columns"].items()],
            ),
            f"Non-timing columns above 0.9: `{separation['non_timing_columns_above_0_9']}`",
            "**How many benign flows the pattern overlap involves**",
            f"`{analysis['pattern_concentration']}`",
            "**Latency check**",
            f"`{analysis['latency_check']}`",
            "**Duration and hosts**",
            f"Portscan: `{timing['portscan']}`",
            f"Lookalike benign: `{timing['lookalike_benign']}`",
            "**Permutation importance on Portscan and lookalike benign flows**",
            f"Sample: {top['sample_rows']:,} rows, PR-AUC {top['baseline_pr_auc']:.4f}.",
            table(
                ["Feature", "PR-AUC drop"],
                [[k, f"{v:.4f}"] for k, v in top["largest_drops"].items()],
            ),
            "**Time-blocked binary detection**",
            table(["Model", "Label", "Flows", "Flagged share"], blocked),
            "**Time-blocked multiclass**",
            table(["Model", "Precision", "Recall", "F1", "Predicted as"], multiclass),
        ]
    )


def write_report(paths: RunPaths, settings: ModelSettings, config: Config) -> None:
    results = load_results(paths)
    binary = grouped(results, "binary")
    multiclass = grouped(results, "multiclass")
    point = f"fpr_{settings.run['primary_fpr_budget']}"
    strict_point = f"fpr_{min(settings.run['fpr_budgets'])}"
    seed = settings.run["seeds"][0]
    parts = [
        "# Milestone 4 Result Tables",
        "**Generated file: do not edit.** Created by `python -m nids.models.run --stage report`.",
        f"Results: {len(results)} evaluations. Mean ± standard deviation across seeds.",
        "`LOW` marks fewer than 100 evaluation flows. Treat those rates as indicative only.",
        "## Selected settings (validation only)",
        selection_table(paths),
        "## Fit details",
        fit_table(paths),
        f"## Binary results at the primary budget (`{point}`), all flows",
        binary_comparison(binary, point, "all_flows"),
        "## Binary results, TCP flows only",
        binary_comparison(binary, point, "tcp"),
        "## Binary results, UDP flows only",
        binary_comparison(binary, point, "udp"),
        "## Binary results, unseen patterns only",
        binary_comparison(binary, point, "unseen_pattern"),
        "## Binary results, excluding reverse scan flows",
        binary_comparison(binary, point, "excluding_reverse_scan_flows"),
        f"## Binary results at the strict budget (`{strict_point}`), all flows",
        binary_comparison(binary, strict_point, "all_flows"),
        "## Binary results at the best validation F1, all flows",
        binary_comparison(binary, "best_f1", "all_flows"),
        "## Precision at realistic attack rates",
        base_rate_table(binary, point, settings.run["base_rates"]),
        f"## Binary confusion counts, seed {seed}",
        binary_confusion_table(binary, point, seed),
        f"## False-positive behaviour, seed {seed}",
        false_positive_table(binary, point, seed),
    ]
    for split, variant in (
        ("friday_holdout", "refit"),
        ("friday_holdout", "train"),
        ("time_blocked_gap120", "train"),
    ):
        parts += [
            f"## Flagged share by label: {split}, fit on {variant}",
            per_label_table(binary, point, split, variant, "per_label"),
            f"## Flagged share by label, unseen patterns: {split}, fit on {variant}",
            per_label_table(binary, point, split, variant, "per_label_unseen_pattern"),
        ]
    parts += [
        "## Multiclass comparison",
        multiclass_comparison(multiclass),
        "## Multiclass per-class results",
        multiclass_per_class(multiclass),
        "## Multiclass confusion matrices",
        confusion_matrices(multiclass, seed),
        "## Portscan analysis",
        portscan_section(paths),
    ]
    output = config.paths.results.parent / "docs" / "m4_result_tables.md"
    output.write_text("\n\n".join(parts) + "\n", encoding="utf-8")
    print(f"Wrote {output.name} from {len(results)} evaluations.")
