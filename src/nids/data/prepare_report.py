"""Turn split results into Markdown tables, so every number comes from a saved run."""

from nids.data.audit_report import table


def cleaning_section(results: dict) -> str:
    return table(["Change", "Rows"], [[k, f"{v:,}"] for k, v in results["cleaning"].items()])


def scenarios_section(results: dict) -> str:
    rows = [
        [
            name,
            f"{item['rows']:,}",
            f"{item['benign_target']:,}",
            f"{item['attack_target']:,}",
            f"{item['set_aside_protocol_zero']:,}",
            f"{item['set_aside_attempted']:,}",
            f"{item['attempted_relabelled_benign']:,}",
            f"{item['attempted_counted_as_attack']:,}",
        ]
        for name, item in results["scenarios"].items()
    ]
    headers = [
        "Scenario",
        "Rows",
        "Benign target",
        "Attack target",
        "Protocol 0 set aside",
        "Attempted set aside",
        "Attempted as benign",
        "Attempted as attack",
    ]
    return table(headers, rows)


def features_section(results: dict) -> str:
    rows = [
        [name, item["count"], item["pattern_columns"], ", ".join(item["excluded"]) or "none"]
        for name, item in results["feature_sets"].items()
    ]
    return table(["Set", "Features", "Non-timing features", "Excluded beyond identifiers"], rows)


def roles_section(results: dict) -> str:
    rows = []
    for split in results["splits"]:
        for role, item in split["roles"].items():
            rows.append([split["name"], role, f"{item['rows']:,}", f"{item['attack']:,}"])
    return table(["Split", "Role", "Rows", "Attack rows"], rows)


def checks_section(results: dict) -> str:
    rows = [
        [s["name"], ", ".join(s["tasks"]), "; ".join(s["checks_passed"]), s["excluded"] or "none"]
        for s in results["splits"]
    ]
    return table(["Split", "Tasks", "Hard checks passed", "Rows excluded"], rows)


def subsets_section(results: dict) -> str:
    rows = []
    for split in results["splits"]:
        subsets = split["evaluation_subsets"]
        rows.append(
            [split["name"]]
            + [
                f"{subsets[name]['rows']:,} / {subsets[name]['attack']:,}"
                for name in ("all_flows", "tcp", "udp", "unseen_pattern", "unseen_pattern_tcp")
            ]
        )
    headers = ["Split", "All", "TCP", "UDP", "Unseen pattern", "Unseen pattern TCP"]
    return "Each cell shows rows / attack rows.\n\n" + table(headers, rows)


def leakage_section(results: dict) -> str:
    rows = []
    for split in results["splits"]:
        leak = split["group_leakage"]
        attack = max(leak["test_attack_rows"], 1)
        rows.append(
            [
                split["name"],
                split["leakage_compared_with"],
                f"{leak['attack_pattern_matches_true_benign_in_train']:,}",
                f"{leak['test_attack_rows']:,}",
                f"{leak['exact_vector_in_train_attack']:,}",
                f"{leak['pattern_in_train_attack']:,}",
                f"{leak['pattern_in_train_attack'] / attack * 100:.2f}%",
                f"{leak['flow_id_in_train_attack']:,}",
                f"{leak['attack_rows_from_training_attack_source']:,}",
            ]
        )
    headers = [
        "Split",
        "Compared with",
        "Attack rows matching benign training pattern",
        "Test attack rows",
        "Exact vector in train",
        "Pattern in train",
        "Pattern share",
        "Flow ID in train",
        "Source seen in training attacks",
    ]
    return table(headers, rows)


def unseen_section(results: dict) -> str:
    sections = []
    for split in results["splits"]:
        counts = split["group_leakage"]["unseen_pattern_attack_by_label"]
        if split["name"].startswith(("friday", "time_blocked_gap120", "random")):
            rows = [[label, f"{count:,}"] for label, count in sorted(counts.items())]
            sections.append(
                f"**{split['name']}**\n\n" + table(["Attack label", "Unseen-pattern rows"], rows)
            )
    return "\n\n".join(sections)


def time_block_labels_section(results: dict) -> str:
    split = next(s for s in results["splits"] if s["name"] == "time_blocked_gap120")
    labels = sorted({label for role in split["roles"].values() for label in role["labels"]})
    rows = [
        [label] + [f"{split['roles'][role]['labels'].get(label, 0):,}" for role in split["roles"]]
        for label in labels
    ]
    return table(["Label", *split["roles"].keys()], rows)


def multiclass_section(results: dict) -> str:
    plan = results["multiclass_plan"]
    excluded = [
        [label, item["train"], item["validation"], item["test"], item["reason"]]
        for label, item in plan["excluded"].items()
    ]
    return (
        f"Split: `{plan['split']}`. Minimum test flows: {plan['min_test_flows']}.\n\n"
        f"Scored classes ({len(plan['included'])}): {', '.join(plan['included'])}.\n\n"
        f"Rows: `{plan['rows']}`\n\n"
        + table(["Excluded class", "Train", "Validation", "Test", "Reason"], excluded)
    )


def conflicts_section(results: dict) -> str:
    sections = []
    for feature_set, labels in results["pattern_conflicts"].items():
        rows = [
            [
                label,
                f"{item['flows']:,}",
                f"{item['matches_true_benign']:,}",
                f"{item['matches_true_benign'] / item['flows'] * 100:.2f}%",
                f"{item['matches_attempted']:,}",
                f"{item['matches_only_attempted']:,}",
            ]
            for label, item in sorted(labels.items())
        ]
        headers = [
            "Label",
            "Flows",
            "Match true benign",
            "Share",
            "Match Attempted",
            "Match only Attempted",
        ]
        sections.append(f"**Feature set: {feature_set}**\n\n" + table(headers, rows))
    return "\n\n".join(sections)


def unsplit_section(results: dict) -> str:
    rows = [
        [split["name"], group] for split in results["splits"] for group in split["unsplit_groups"]
    ]
    return table(["Split", "Group kept entirely in training"], rows)


def gap_section(results: dict) -> str:
    rows = [
        [
            item["gap_seconds"],
            f"{item['purged']:,}",
            item["scored_classes"],
            f"{item['test_attack_rows']:,}",
            f"{item['pattern_in_train_attack'] / max(item['test_attack_rows'], 1) * 100:.2f}%",
            f"{item['classes_sharing_a_run_with_train']} of {item['classes_in_test']}",
            ", ".join(item["unsplit_confirmed_attacks"]) or "none",
        ]
        for item in results["gap_validation"]
    ]
    headers = [
        "Gap (s)",
        "Purged",
        "Scored classes",
        "Test attack rows",
        "Pattern in train",
        "Classes sharing a run with train",
        "Confirmed attacks not split",
    ]
    return table(headers, rows)


def blocks_section(results: dict) -> str:
    split = next(s for s in results["splits"] if s["name"] == "time_blocked_gap120")
    rows = [
        [
            r["label"],
            r["day"],
            f"{r['train']:,}",
            f"{r['validation']:,}",
            f"{r['test']:,}",
            f"{r['purged']:,}",
            r.get("train_last", "not split")[:19],
            r.get("validation_first", "")[:19],
            r.get("validation_last", "")[:19],
            r.get("test_first", "")[:19],
        ]
        for r in split["block_records"]
    ]
    headers = [
        "Group",
        "Day",
        "Train",
        "Validation",
        "Test",
        "Purged",
        "Train last",
        "Validation first",
        "Validation last",
        "Test first",
    ]
    return "Split: `time_blocked_gap120`.\n\n" + table(headers, rows)


def run_overlap_section(results: dict) -> str:
    split = next(s for s in results["splits"] if s["name"] == "time_blocked_gap120")
    rows = [
        [label, i["runs_in_train"], i["runs_in_test"], i["runs_in_both"]]
        for label, i in split["attack_run_overlap"].items()
    ]
    return table(["Attack label", "Runs in train", "Runs in test", "Runs in both"], rows)


def preprocessor_section(results: dict) -> str:
    rows = [
        [
            item["feature_set"],
            item["fitted_on"],
            item["output_shape"],
            item["missing_after_imputation"],
            item["infinite_after_imputation"],
        ]
        for item in results["preprocessor_checks"]
    ]
    return table(["Feature set", "Fitted on", "Test output shape", "Missing", "Infinite"], rows)


SECTIONS = [
    ("Value cleaning", cleaning_section),
    ("Scenarios", scenarios_section),
    ("Feature sets", features_section),
    ("Split sizes", roles_section),
    ("Hard checks", checks_section),
    ("Evaluation populations", subsets_section),
    ("Remaining group leakage", leakage_section),
    ("Unseen-pattern attack rows", unseen_section),
    ("Time-blocked split by label", time_block_labels_section),
    ("Gap validation", gap_section),
    ("Block boundaries and counts", blocks_section),
    ("Attack-run overlap", run_overlap_section),
    ("Groups that could not be split", unsplit_section),
    ("Attack patterns that also occur as benign", conflicts_section),
    ("Multiclass plan", multiclass_section),
    ("Preprocessing check", preprocessor_section),
]


def render_tables(results: dict, run_id: str) -> str:
    header = (
        "# Split Evidence Tables\n\n"
        "**Generated file: do not edit.** Created by `python -m nids.data.prepare`.\n\n"
        f"Run: `{run_id}`. No model was trained.\n"
    )
    body = [f"## {title}\n\n{render(results)}" for title, render in SECTIONS]
    return header + "\n" + "\n\n".join(body) + "\n"
