"""Turn audit results into Markdown tables.

The tables are generated so every number comes straight from the saved audit run.
"""


def table(headers: list[str], rows: list[list]) -> str:
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    lines += ["| " + " | ".join(str(cell) for cell in row) + " |" for row in rows]
    return "\n".join(lines)


def percent(value: float, digits: int = 2) -> str:
    return f"{value * 100:.{digits}f}%"


def files_section(results: dict) -> str:
    rows = [
        [day, f"{i['rows']:,}", f"{i['csv_records']:,}", i["columns"], i["memory_gib"]]
        for day, i in results["files"].items()
    ]
    return table(["File", "Rows", "CSV records", "Columns", "Memory GiB"], rows)


def labels_section(results: dict) -> str:
    labels = results["labels"]
    days = list(results["files"])
    rows = [
        [label] + [f"{counts.get(day, 0):,}" for day in days] + [f"{sum(counts.values()):,}"]
        for label, counts in sorted(labels["by_day"].items())
    ]
    summary = table(
        ["Measure", "Value"],
        [
            ["Total flows", f"{labels['total_flows']:,}"],
            ["Benign", f"{labels['benign_flows']:,}"],
            ["Confirmed attack", f"{labels['attack_flows_primary']:,}"],
            ["Attempted (excluded from primary)", f"{labels['attempted_flows']:,}"],
            ["Attack share of primary set", percent(labels["attack_share_primary"])],
            ["Largest to smallest class", f"{labels['largest_to_smallest_class_ratio']:,.0f} : 1"],
            ["Labels with no family mapping", labels["unmapped_labels"]],
        ],
    )
    return table(["Label"] + days + ["Total"], rows) + "\n\n" + summary


def attempted_section(results: dict) -> str:
    attempted = results["attempted"]
    checks = table(
        ["Consistency check", "Rows"],
        [
            ["Attempted suffix without category", attempted["suffix_without_category"]],
            ["Category without Attempted suffix", attempted["category_without_suffix"]],
            ["Unknown category codes", attempted["unknown_categories"]],
        ],
    )
    by_category = table(
        ["Category", "Flows"], [[k, f"{v:,}"] for k, v in attempted["by_category"].items()]
    )
    by_label = table(
        ["Label", "Category", "Flows"],
        [
            [row["label"], row["category"], f"{row['flows']:,}"]
            for row in attempted["by_label_and_category"]
        ],
    )
    return "\n\n".join([checks, by_category, by_label])


def missing_section(results: dict) -> str:
    missing = results["missing"]
    rows = [[f"NaN: {k}", f"{v:,}"] for k, v in missing["nan_by_column"].items()]
    rows += [[f"Infinity: {k}", f"{v:,}"] for k, v in missing["infinity_by_column"].items()]
    rows.append(["Rows affected", f"{missing['rows_affected']:,}"])
    return table(["Item", "Count"], rows) + f"\n\nBy label: `{missing['rows_affected_by_label']}`"


def validity_section(results: dict) -> str:
    validity = results["validity"]
    rows = [
        [key.replace("_", " "), value]
        for key, value in validity.items()
        if key != "negative_values_by_column"
    ]
    negatives = table(
        ["Column with negative values", "Rows"],
        [[k, f"{v:,}"] for k, v in validity["negative_values_by_column"].items()],
    )
    return table(["Check", "Result"], rows) + "\n\n" + negatives


def duplicates_section(results: dict) -> str:
    duplicates = results["duplicates"]
    summary = [
        [key.replace("_", " "), f"{value:,}" if isinstance(value, int) else f"{value:.4f}"]
        for key, value in duplicates.items()
        if isinstance(value, (int, float))
    ]
    per_label = [
        [label, f"{item['duplicates']:,}", percent(item["share"])]
        for label, item in sorted(duplicates["by_label"].items())
    ]
    conflicts = [[k, f"{v:,}"] for k, v in duplicates["conflict_rows_by_label"].items()]
    return "\n\n".join(
        [
            table(["Measure", "Value"], summary),
            table(["Label", "Extra copies", "Share of label"], per_label),
            table(["Label in benign/attack conflicts", "Rows"], conflicts),
        ]
    )


def selection_section(results: dict) -> str:
    selection = results["zero_payload_selection"]
    rows = []
    for name in ("benign", "confirmed_attack", "attempted"):
        item = selection[name]
        share = item["zero_forward_bytes"] / max(item["flows"], 1)
        rows.append([name, f"{item['flows']:,}", f"{item['zero_forward_bytes']:,}", percent(share)])
    by_label = selection["zero_forward_confirmed_by_label"]
    return (
        table(["Group", "Flows", "Zero forward bytes", "Share"], rows)
        + f"\n\nConfirmed attacks with zero forward bytes, by label: `{by_label}`"
    )


def identity_section(results: dict) -> str:
    rows = []
    for label, item in sorted(results["identity"].items()):
        rows.append(
            [
                label,
                f"{item['flows']:,}",
                f"{item['src_ip']['top_value']} ({percent(item['src_ip']['top_share'], 1)})",
                f"{item['dst_ip']['top_value']} ({percent(item['dst_ip']['top_share'], 1)})",
                f"{item['dst_port']['top_value']} ({percent(item['dst_port']['top_share'], 1)})",
                item["dst_port"]["distinct"],
            ]
        )
    return table(["Label", "Flows", "Top source", "Top destination", "Top port", "Ports"], rows)


def auc_section(results: dict) -> str:
    auc = results["univariate_auc"]
    identifiers = [[k, f"{v:.4f}"] for k, v in auc["identifiers"].items()]
    top = [[k, f"{v:.4f}"] for k, v in auc["top_features"].items()]
    return (
        table(["Identifier or context column", "Separation"], identifiers)
        + "\n\n"
        + table(["Top single column", "Separation"], top)
    )


def shortcuts_section(results: dict) -> str:
    rows = [
        [
            item["label"],
            item["feature"],
            item["value"],
            percent(item["class_coverage"], 1),
            percent(item["benign_share"], 3),
        ]
        for item in results["value_shortcuts"]
    ]
    return table(["Label", "Feature", "Exact value", "Class covered", "Benign share"], rows)


def time_section(results: dict) -> str:
    rows = [
        [label, f"{i['flows']:,}", ", ".join(i["days"]), i["first"][:19], i["last"][:19], i["runs"]]
        for label, i in sorted(results["time"]["classes"].items())
    ]
    order = results["time"]["share_out_of_time_order_by_day"]
    return (
        table(["Label", "Flows", "Days", "First", "Last", "Runs"], rows)
        + f"\n\nShare of rows out of time order, by day: `{order}`"
    )


def related_section(results: dict) -> str:
    rows = [[k.replace("_", " "), f"{v:,}"] for k, v in results["related_flows"].items()]
    return table(["Measure", "Value"], rows)


def feasibility_section(results: dict) -> str:
    feasibility = results["split_feasibility"]
    rows = []
    for label, item in sorted(feasibility["per_class"].items()):
        rows.append(
            [
                label,
                item["family"],
                f"{item['flows']:,}",
                f"{item['time_block']['test']:,}",
                "yes" if item["time_block_multiclass_ok"] else "no",
                "yes" if item["in_friday_test"] else "no",
                "yes" if item["label_seen_before_friday"] else "no",
                "yes" if item["family_seen_before_friday"] else "no",
            ]
        )
    headers = [
        "Label",
        "Family",
        "Flows",
        "Time-block test flows",
        "Enough for per-class score",
        "In Friday test",
        "Label seen before Friday",
        "Family seen before Friday",
    ]
    overlap = feasibility["friday_rows_with_vector_seen_earlier"]
    total = feasibility["friday_test_flows"]
    return (
        table(headers, rows)
        + f"\n\nFriday rows whose feature vector also appears earlier: {overlap:,} of {total:,}."
        + f"\n\nBy label: `{feasibility['friday_rows_seen_earlier_by_label']}`"
        + f"\n\nFlows per family: `{feasibility['family_flows']}`"
    )


def attempted_impact_section(results: dict) -> str:
    rows = [
        [label, f"{i['confirmed']:,}", f"{i['attempted']:,}", percent(i["excluded_share"], 1)]
        for label, i in sorted(results["attempted_impact"].items())
    ]
    return table(["Attack", "Confirmed", "Attempted", "Share excluded"], rows)


def structural_section(results: dict) -> str:
    structural = results["structural_duplicates"]
    uniques = structural["unique_vectors_by_label"]
    rows = [
        [label, f"{uniques[label]:,}", percent(share, 1)]
        for label, share in sorted(structural["extra_copy_share_by_label"].items())
    ]
    matching = structural["attack_rows_matching_benign_by_label"]
    return (
        f"Compared {structural['columns_compared']} non-timing features. "
        f"Overall extra-copy share: {percent(structural['extra_copy_share'])}.\n\n"
        + table(["Label", "Unique vectors", "Extra-copy share"], rows)
        + f"\n\nAttack rows matching a benign vector, by label: `{matching}`"
    )


def cross_family_section(results: dict) -> str:
    cross = results["cross_family"]
    rows = [
        [family, f"{i['flows']:,}", percent(i["share_matching_other_families"], 1)]
        for family, i in cross["structural_overlap_by_family"].items()
    ]
    return (
        table(["Family", "Flows", "Vectors also in another family"], rows)
        + "\n\nFlows with `Total Length of Bwd Packet` = 11595: "
        + f"`{cross['bwd_length_11595_by_label']}`"
    )


def redundant_section(results: dict) -> str:
    redundant = results["redundant_columns"]
    groups = [[", ".join(group)] for group in redundant["identical_groups"]]
    pairs = [
        [item["first"], item["second"], f"{item['correlation']:.5f}"]
        for item in redundant["high_correlation_pairs"]
    ]
    return (
        table(["Columns with identical values on every row"], groups)
        + "\n\n"
        + table(["First", "Second", "Correlation"], pairs)
    )


def closed_world_section(results: dict) -> str:
    world = results["closed_world"]
    rows = [
        [protocol, f"{item['benign']:,}", f"{item['attack']:,}"]
        for protocol, item in world["by_protocol"].items()
    ]
    return (
        table(["Protocol", "Benign", "Attack"], rows)
        + f"\n\nBenign TCP flows: {world['benign_tcp_flows']:,}."
        + f"\n\nTop benign destination ports: `{world['benign_top_ports']}`"
    )


def unusual_section(results: dict) -> str:
    rows = [[key.replace("_", " "), value] for key, value in results["unusual_records"].items()]
    return table(["Item", "Value"], rows)


SECTIONS = [
    ("File structure", files_section),
    ("Labels and class imbalance", labels_section),
    ("Attempted flows", attempted_section),
    ("Missing and infinite values", missing_section),
    ("Record validity", validity_section),
    ("Duplicates", duplicates_section),
    ("Zero forward bytes and the Attempted exclusion", selection_section),
    ("Host and port concentration", identity_section),
    ("Single-column separation", auc_section),
    ("Exact-value shortcuts", shortcuts_section),
    ("Timing of each class", time_section),
    ("Related flows", related_section),
    ("Split feasibility", feasibility_section),
    ("Impact of excluding Attempted flows", attempted_impact_section),
    ("Duplicates ignoring timing", structural_section),
    ("Overlap between attack families", cross_family_section),
    ("Redundant columns", redundant_section),
    ("Traffic with no attacks", closed_world_section),
    ("Unusual records", unusual_section),
]


def render_tables(results: dict, run_id: str, dataset_sha256: str) -> str:
    header = (
        "# Dataset Audit Tables\n\n"
        "**Generated file: do not edit.** Created by `python -m nids.data.audit`.\n\n"
        f"Run: `{run_id}`. Dataset SHA-256: `{dataset_sha256}`.\n"
    )
    body = [f"## {title}\n\n{render(results)}" for title, render in SECTIONS]
    return header + "\n" + "\n\n".join(body) + "\n"
