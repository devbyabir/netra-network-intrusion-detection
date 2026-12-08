"""Portscan error analysis.

The audit found that 99.52% of Friday Portscan flows match a true benign pattern once ports
and timing are removed. High Portscan scores are therefore suspect until explained. This
analysis asks where detection comes from, using the frozen models and thresholds, plus
feature-group experiments that are predeclared here and select nothing.
"""

import json

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import average_precision_score, roc_auc_score

from nids.data.features import (
    PROTOCOL_FEATURES,
    get_feature_columns,
    structural_columns,
)
from nids.data.label_review import scan_window_names
from nids.data.schema import timing_columns
from nids.data.splits import REFIT_TRAIN, TEST, TRAIN, VALIDATION
from nids.evaluation.metrics import (
    binary_metrics,
    per_label_detection,
    threshold_for_fpr,
    wilson_interval,
)
from nids.models.estimators import attack_scores
from nids.models.pipeline import (
    ExperimentData,
    RunPaths,
    save_json,
    verify_frozen_selections,
)
from nids.models.settings import REFIT_VARIANT, TRAIN_VARIANT, Experiment, ModelSettings

SPLIT = "friday_holdout"
PORTSCAN = "Portscan"
ABLATION_MODEL = "hist_gradient_boosting"
TOP_COLUMNS = 12
FAST_FLOW_MICROSECONDS = 100


def feature_groups(feature_set: str) -> dict[str, list[str]]:
    """Define the predeclared feature groups for the Portscan ablation."""
    primary = get_feature_columns(feature_set)
    timing = [column for column in primary if column in set(timing_columns())]
    return {
        "primary": primary,
        "with_destination_port": [*primary, "Dst Port"],
        "strict": get_feature_columns("strict"),
        "no_protocol": [c for c in primary if c not in PROTOCOL_FEATURES],
        "no_timing": structural_columns(feature_set),
        "timing_only": timing,
    }


def benign_pattern_mask(data: ExperimentData, rows: np.ndarray) -> np.ndarray:
    """Mark benign rows whose non-timing pattern also occurs among labelled Portscan flows."""
    frame = data.frame
    patterns = data.hashes.structural
    scans = (frame["analysis_label"] == PORTSCAN).to_numpy()
    benign = (frame["binary_target"] == 0).to_numpy()
    matches = np.isin(patterns[rows], patterns[scans])
    return matches & benign[rows]


def detection_by_group(flagged: np.ndarray, groups: np.ndarray) -> dict:
    result = {}
    for group in sorted({str(value) for value in groups}):
        rows = groups == group
        hits, total = int(flagged[rows].sum()), int(rows.sum())
        result[group] = {
            "flows": total,
            "flagged": hits,
            "flagged_share": hits / total,
            "interval": wilson_interval(hits, total),
        }
    return result


def describe_errors(
    data: ExperimentData, rows: np.ndarray, scores: np.ndarray, threshold: float
) -> dict:
    """Break down Portscan misses, and false alarms that resemble scans."""
    frame = data.frame.iloc[rows]
    flagged = scores > threshold
    scans = (frame["analysis_label"] == PORTSCAN).to_numpy()
    benign = (frame["binary_target"] == 0).to_numpy()
    lookalike = benign_pattern_mask(data, rows)
    packets = (frame["Total Fwd Packet"] + frame["Total Bwd packets"]).to_numpy()
    packet_group = np.where(packets <= 2, "2 packets", "3 or more packets")
    windows = scan_window_names(frame.loc[scans, "timestamp_parsed"])

    # Portscan against only the benign flows it cannot be told from without timing.
    confusable = scans | lookalike
    target = scans[confusable].astype(int)
    return {
        "portscan_vs_all_benign": binary_metrics(
            np.concatenate([np.ones(scans.sum(), int), np.zeros(benign.sum(), int)]),
            np.concatenate([flagged[scans], flagged[benign]]),
            [],
        ),
        "portscan_vs_lookalike_benign": binary_metrics(target, flagged[confusable], []),
        "lookalike_benign_flows": int(lookalike.sum()),
        "other_benign_false_positive_share": float(flagged[benign & ~lookalike].mean()),
        "by_published_scan_window": detection_by_group(flagged[scans], windows),
        "by_packet_count": detection_by_group(flagged[scans], packet_group[scans]),
        "missed_top_ports": {
            int(k): int(v)
            for k, v in frame.loc[scans & ~flagged, "Dst Port"].value_counts().head(8).items()
        },
        "false_positive_top_ports": {
            int(k): int(v)
            for k, v in frame.loc[benign & flagged, "Dst Port"].value_counts().head(8).items()
        },
        "reverse_scan_flows": detection_by_group(
            flagged[frame["reverse_scan_flow"].to_numpy()],
            np.full(int(frame["reverse_scan_flow"].sum()), "reverse flows"),
        ),
    }


def separation_on_lookalikes(data: ExperimentData, rows: np.ndarray) -> dict:
    """Measure which single columns split Portscan from benign flows sharing its patterns."""
    frame = data.frame.iloc[rows]
    scans = (frame["analysis_label"] == PORTSCAN).to_numpy()
    confusable = scans | benign_pattern_mask(data, rows)
    selected = frame[confusable]
    target = scans[confusable].astype(int)
    if target.min() == target.max():
        return {
            "flows": int(confusable.sum()),
            "portscan_flows": int(target.sum()),
            "top_columns": {},
            "non_timing_columns_above_0_9": [],
        }
    scores = {}
    for column in get_feature_columns(data.feature_set):
        values = selected[column].fillna(selected[column].median())
        if values.nunique() > 1:
            auc = roc_auc_score(target, values)
            scores[column] = float(max(auc, 1 - auc))
    ordered = sorted(scores.items(), key=lambda item: item[1], reverse=True)
    return {
        "flows": int(confusable.sum()),
        "portscan_flows": int(target.sum()),
        "top_columns": dict(ordered[:TOP_COLUMNS]),
        "non_timing_columns_above_0_9": sorted(
            c for c, v in scores.items() if v > 0.9 and c not in set(timing_columns())
        ),
    }


def describe_timing(data: ExperimentData, rows: np.ndarray) -> dict:
    """Compare duration for Portscan and its lookalikes, to look for a testbed effect."""
    frame = data.frame.iloc[rows]
    scans = (frame["analysis_label"] == PORTSCAN).to_numpy()
    lookalike = benign_pattern_mask(data, rows)

    def summary(mask: np.ndarray) -> dict:
        values = frame.loc[mask, "Flow Duration"]
        quantiles = values.quantile([0.1, 0.5, 0.9])
        return {
            "flows": int(mask.sum()),
            "duration_p10_us": float(quantiles[0.1]),
            "duration_median_us": float(quantiles[0.5]),
            "duration_p90_us": float(quantiles[0.9]),
            "top_sources": frame.loc[mask, "Src IP"].value_counts().head(3).to_dict(),
            "top_destinations": frame.loc[mask, "Dst IP"].value_counts().head(3).to_dict(),
        }

    return {"portscan": summary(scans), "lookalike_benign": summary(lookalike)}


def pattern_concentration(data: ExperimentData) -> dict:
    """Measure how many benign flows the Portscan pattern overlap really involves.

    A high share of scans can match benign patterns even when very few benign flows take
    part, so both sides of the overlap must be counted.
    """
    frame = data.frame
    patterns = pd.Series(data.hashes.structural)
    scans = (frame["analysis_label"] == PORTSCAN).to_numpy()
    true_benign = ((frame["binary_target"] == 0) & ~frame["attempted"]).to_numpy()
    scan_counts = patterns[scans].value_counts()
    benign_counts = patterns[true_benign].value_counts()
    shared = scan_counts.index.intersection(benign_counts.index)
    table = pd.DataFrame(
        {"scans": scan_counts.reindex(shared), "benign": benign_counts.reindex(shared)}
    ).sort_values("scans", ascending=False)
    return {
        "portscan_flows": int(scans.sum()),
        "true_benign_flows": int(true_benign.sum()),
        "portscan_patterns": int(len(scan_counts)),
        "shared_patterns": int(len(shared)),
        "portscan_flows_in_shared_patterns": int(table["scans"].sum()),
        "benign_flows_in_shared_patterns": int(table["benign"].sum()),
        "top_shared_patterns": [
            {"portscan_flows": int(row.scans), "benign_flows": int(row.benign)}
            for row in table.head(8).itertuples()
        ],
    }


def latency_check(data: ExperimentData, rows: np.ndarray) -> dict:
    """Test whether Portscan's speed could simply reflect a short network path."""
    frame = data.frame.iloc[rows]
    scans = (frame["analysis_label"] == PORTSCAN).to_numpy()
    benign = (frame["binary_target"] == 0).to_numpy()
    packets = frame["Total Fwd Packet"] + frame["Total Bwd packets"]
    two_packet_tcp = ((packets == 2) & (frame["Protocol"] == 6)).to_numpy()
    fast = (frame["Flow Duration"] <= FAST_FLOW_MICROSECONDS).to_numpy()
    internal = frame["Dst IP"].str.startswith("192.168.10.").to_numpy()
    lookalike = benign_pattern_mask(data, rows)

    def share(mask: np.ndarray) -> dict:
        total = int(mask.sum())
        hits = int((mask & fast).sum())
        return {"flows": total, "fast": hits, "fast_share": hits / total if total else None}

    return {
        "fast_threshold_microseconds": FAST_FLOW_MICROSECONDS,
        "portscan": share(scans),
        "benign_two_packet_tcp": share(benign & two_packet_tcp),
        "benign_two_packet_tcp_internal": share(benign & two_packet_tcp & internal),
        "lookalike_internal": share(lookalike & internal),
        "lookalike_external": share(lookalike & ~internal),
        "benign_all": share(benign),
    }


def fit_feature_group(
    data: ExperimentData, params: dict, seed: int, columns: list[str], role: str, split
):
    """Fit the ablation model on a feature group with the frozen parameters."""
    rows = split.roles[role]
    model = HistGradientBoostingClassifier(random_state=seed, **params)
    return model.fit(data.frame[columns].iloc[rows], data.frame["binary_target"].to_numpy()[rows])


def run_ablation(data: ExperimentData, settings: ModelSettings, paths: RunPaths) -> dict:
    """Refit on each feature group, setting each threshold from Thursday as usual."""
    selection_path = paths.selection / f"binary__{SPLIT}__{ABLATION_MODEL}.json"
    params = json.loads(selection_path.read_text(encoding="utf-8"))["chosen_params"]
    split = data.splits[SPLIT]
    seed = settings.run["seeds"][0]
    budget = settings.run["primary_fpr_budget"]
    frame = data.frame
    target = frame["binary_target"].to_numpy()
    test = split.roles[TEST]
    validation = split.roles[VALIDATION]
    scans = (frame["analysis_label"] == PORTSCAN).to_numpy()[test]
    benign = target[test] == 0
    lookalike = benign_pattern_mask(data, test)

    results = {}
    for name, columns in feature_groups(data.feature_set).items():
        model = fit_feature_group(data, params, seed, columns, TRAIN, split)
        validation_scores = model.predict_proba(frame[columns].iloc[validation])[:, 1]
        threshold = threshold_for_fpr(validation_scores[target[validation] == 0], budget)
        unseen_scores = model.predict_proba(frame[columns].iloc[test])[:, 1]
        refit = fit_feature_group(data, params, seed, columns, REFIT_TRAIN, split)
        scores = refit.predict_proba(frame[columns].iloc[test])[:, 1]
        flagged = scores > threshold
        results[name] = {
            "features": len(columns),
            "threshold": threshold,
            "pr_auc_portscan_vs_benign": float(
                average_precision_score(scans[scans | benign].astype(int), scores[scans | benign])
            ),
            "portscan_recall": float(flagged[scans].mean()),
            "portscan_recall_no_scans_in_training": float(
                (unseen_scores[scans] > threshold).mean()
            ),
            "benign_fpr_no_scans_in_training": float((unseen_scores[benign] > threshold).mean()),
            "benign_false_positive_rate": float(flagged[benign].mean()),
            "lookalike_benign_false_positive_rate": float(flagged[lookalike].mean()),
        }
        print(f"  ablation {name}: {results[name]}", flush=True)
    return results


def run_portscan_analysis(data: ExperimentData, settings: ModelSettings, paths: RunPaths) -> None:
    verify_frozen_selections(paths)
    split = data.splits[SPLIT]
    rows = split.roles[TEST]
    seed = settings.run["seeds"][0]
    budget_key = f"fpr_{settings.run['primary_fpr_budget']}"

    models = {}
    for model_name in settings.models_for("binary"):
        for variant in (TRAIN_VARIANT, REFIT_VARIANT):
            key = Experiment("binary", SPLIT, model_name, seed, variant).key
            record = json.loads((paths.fitted / f"{key}.json").read_text(encoding="utf-8"))
            scores = np.load(paths.scores / f"{key}.npy").astype("float64")
            threshold = record["thresholds"][budget_key]["threshold"]
            models[f"{model_name}__{variant}"] = describe_errors(data, rows, scores, threshold)

    # Time-blocked models have seen earlier parts of the same scan.
    blocked = data.splits["time_blocked_gap120"]
    blocked_results = {}
    labels = data.frame["analysis_label"].to_numpy()
    for model_name in settings.models_for("binary"):
        key = Experiment("binary", blocked.name, model_name, seed).key
        record = json.loads((paths.fitted / f"{key}.json").read_text(encoding="utf-8"))
        scores = np.load(paths.scores / f"{key}.npy").astype("float64")
        flagged = scores > record["thresholds"][budget_key]["threshold"]
        detection = per_label_detection(
            labels[blocked.roles[TEST]], flagged, data.low_confidence_flows
        )
        blocked_results[model_name] = {
            label: detection[label]
            for label in (PORTSCAN, "Infiltration - Portscan")
            if label in detection
        }

    multiclass = {}
    for model_name in settings.models_for("multiclass"):
        key = Experiment("multiclass", blocked.name, model_name, seed).key
        path = paths.evaluation / f"{key}.json"
        result = json.loads(path.read_text(encoding="utf-8"))
        classes = result["classes"]
        index = classes.index(PORTSCAN)
        row = result["confusion_matrix"][index]
        multiclass[model_name] = {
            "metrics": result["per_class"][PORTSCAN],
            "predicted_as": {classes[i]: row[i] for i in range(len(classes)) if row[i]},
        }

    results = {
        "budget": budget_key,
        "seed": seed,
        "friday_models": models,
        "time_blocked_binary": blocked_results,
        "time_blocked_multiclass": multiclass,
        "lookalike_separation": separation_on_lookalikes(data, rows),
        "timing": describe_timing(data, rows),
        "pattern_concentration": pattern_concentration(data),
        "latency_check": latency_check(data, rows),
        "feature_group_ablation": run_ablation(data, settings, paths),
        "top_features": permutation_importance_on_lookalikes(data, paths, rows, seed),
    }
    save_json(results, paths.root / "portscan_analysis.json")


def permutation_importance_on_lookalikes(
    data: ExperimentData, paths: RunPaths, rows: np.ndarray, seed: int, sample: int = 30000
) -> dict:
    """Shuffle one feature at a time, and measure what the frozen model loses."""
    key = Experiment("binary", SPLIT, ABLATION_MODEL, seed, REFIT_VARIANT).key
    model = joblib.load(paths.models / f"{key}.joblib")
    frame = data.frame.iloc[rows]
    scans = (frame["analysis_label"] == PORTSCAN).to_numpy()
    confusable = np.flatnonzero(scans | benign_pattern_mask(data, rows))
    generator = np.random.default_rng(seed)
    chosen = generator.choice(confusable, size=min(sample, len(confusable)), replace=False)
    selected = frame.iloc[chosen].copy()
    target = scans[chosen].astype(int)
    baseline = float(average_precision_score(target, attack_scores(model, selected)))

    drops = {}
    for column in get_feature_columns(data.feature_set):
        shuffled = selected.copy()
        shuffled[column] = generator.permutation(shuffled[column].to_numpy())
        score = average_precision_score(target, attack_scores(model, shuffled))
        drops[column] = baseline - float(score)
    ordered = sorted(drops.items(), key=lambda item: item[1], reverse=True)
    return {
        "sample_rows": len(chosen),
        "portscan_share": float(target.mean()),
        "baseline_pr_auc": baseline,
        "largest_drops": dict(ordered[:TOP_COLUMNS]),
    }
