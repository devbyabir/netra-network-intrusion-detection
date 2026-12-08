"""Analyses of frozen models. They explain results, and select nothing.

Each analysis loads frozen models and thresholds. Test rows are used for explanation only.
"""

import json

import joblib
import numpy as np
import pandas as pd

from nids.data.features import get_feature_columns
from nids.data.label_review import scan_window_names
from nids.data.schema import timing_columns
from nids.data.splits import TEST, TRAIN
from nids.evaluation.metrics import wilson_interval
from nids.evaluation.portscan import benign_pattern_mask
from nids.experiments.runner import RunFolders
from nids.models.estimators import attack_scores
from nids.models.pipeline import ExperimentData, save_json
from nids.models.settings import ModelSettings

PORTSCAN = "Portscan"
PRIMARY_BUDGET = "fpr_0.01"
SHAP_SAMPLE_PER_GROUP = 400
TIMING_FACTORS = (1, 10, 100, 1000)
RATE_MARKERS = ("/s", "Rate")


def job_key(experiment: str, split: str, model: str, seed: int, features: str = "primary") -> str:
    return f"{experiment}__primary__binary__{split}__{model}__{features}__seed{seed}"


def load_job(folders: RunFolders, key: str):
    record = json.loads((folders.fitted / f"{key}.json").read_text(encoding="utf-8"))
    return joblib.load(folders.models / f"{key}.joblib"), record


def share_with_interval(flagged: np.ndarray) -> dict:
    hits, total = int(flagged.sum()), int(len(flagged))
    return {
        "flows": total,
        "flagged": hits,
        "share": hits / total if total else None,
        "interval": wilson_interval(hits, total),
    }


def reconcile_portscan_recall(data: ExperimentData, folders: RunFolders, seeds: list[int]) -> dict:
    """Pin down the Random Forest result with no scans in training.

    The M4 report's 0.9994 and its 'unseen pattern' figures describe different populations,
    so this states the exact split, model, features, rows and training exposure.
    """
    frame = data.frame
    split = data.splits["friday_holdout"]
    train, test = split.roles[TRAIN], split.roles[TEST]
    labels = frame["analysis_label"].to_numpy()
    patterns = data.hashes.structural
    scans = labels[test] == PORTSCAN
    attack_train = frame["binary_target"].to_numpy()[train] == 1
    in_train_attack = np.isin(patterns[test], patterns[train][attack_train])
    in_train_benign = np.isin(patterns[test], patterns[train][~attack_train])
    unseen = ~(in_train_attack | in_train_benign)
    windows = scan_window_names(frame["timestamp_parsed"].iloc[test[scans]])
    results = {
        "split": split.name,
        "evaluation_population": "Friday flows labelled Portscan",
        "portscan_flows": int(scans.sum()),
        "training_exposure": {
            "training_days": sorted(set(frame["day"].iloc[train])),
            "portscan_labelled_training_flows": int(np.isin(labels[train], PORTSCAN).sum()),
            "infiltration_portscan_training_flows": int(
                (labels[train] == "Infiltration - Portscan").sum()
            ),
        },
        "pattern_exposure": {
            "scan_flows_matching_training_attack_pattern": int((scans & in_train_attack).sum()),
            "scan_flows_matching_training_benign_pattern": int((scans & in_train_benign).sum()),
            "scan_flows_with_unseen_pattern": int((scans & unseen).sum()),
        },
        "models": {},
    }
    for model_name in ("random_forest", "hist_gradient_boosting"):
        for seed in seeds:
            model, record = load_job(folders, job_key("core", split.name, model_name, seed))
            threshold = record["thresholds"][PRIMARY_BUDGET]["threshold"]
            scores = attack_scores(model, frame.iloc[test[scans]])
            flagged = scores > threshold
            results["models"][f"{model_name}__seed{seed}"] = {
                "params": {
                    k: v
                    for k, v in record["params"].items()
                    if k in ("max_depth", "max_iter", "max_leaf_nodes")
                },
                "features": len(get_feature_columns("primary")),
                "threshold": threshold,
                "recall": share_with_interval(flagged),
                "recall_on_unseen_pattern": share_with_interval(flagged[unseen[scans]]),
                "median_score": float(np.median(scores)),
                "by_window": {
                    str(name): share_with_interval(flagged[windows == name])
                    for name in sorted(set(windows))
                },
            }
    return results


def scale_timing(frame: pd.DataFrame, factor: float) -> pd.DataFrame:
    """Stretch a flow's timing, as if its packets crossed a slower path.

    Durations and gaps grow by the factor, and rates shrink by it. This only approximates a
    longer path, because a real network would not stretch every value evenly.
    """
    changed = frame.copy()
    for column in timing_columns():
        values = changed[column].astype("float64")
        rate = any(marker in column for marker in RATE_MARKERS)
        changed[column] = values / factor if rate else values * factor
    return changed


def timing_perturbation(data: ExperimentData, folders: RunFolders, seed: int) -> dict:
    """Stretch Portscan timing, and measure how much recall depends on it."""
    frame = data.frame
    results = {}
    for split_name in ("friday_calibrated", "friday_holdout"):
        rows = data.splits[split_name].roles[TEST]
        scans = frame.iloc[rows[frame["analysis_label"].to_numpy()[rows] == PORTSCAN]]
        for model_name in ("random_forest", "hist_gradient_boosting"):
            model, record = load_job(folders, job_key("core", split_name, model_name, seed))
            threshold = record["thresholds"][PRIMARY_BUDGET]["threshold"]
            recalls = {}
            for factor in TIMING_FACTORS:
                scores = attack_scores(model, scale_timing(scans, factor))
                recalls[str(factor)] = float((scores > threshold).mean())
            results[f"{split_name}__{model_name}"] = recalls
    return results


def false_positives_by_hour(data: ExperimentData, folders: RunFolders, seed: int) -> dict:
    """Show whether Friday's false positives concentrate at particular times."""
    frame = data.frame
    rows = data.splits["friday_calibrated"].roles[TEST]
    selected = frame.iloc[rows]
    true_benign = ((selected["binary_target"] == 0) & ~selected["attempted"]).to_numpy()
    hours = selected["timestamp_parsed"].dt.hour.to_numpy()
    results = {}
    for model_name in ("random_forest", "hist_gradient_boosting", "logistic_regression"):
        # Stored scores are float32, which is too coarse to compare with a threshold.
        model, record = load_job(folders, job_key("core", "friday_calibrated", model_name, seed))
        threshold = record["thresholds"][PRIMARY_BUDGET]["threshold"]
        flagged = attack_scores(model, selected) > threshold
        results[model_name] = {
            int(hour): {
                "benign_flows": int((true_benign & (hours == hour)).sum()),
                "fpr": float(flagged[true_benign & (hours == hour)].mean()),
            }
            for hour in sorted(set(hours[true_benign]))
        }
    return results


def threshold_spread(folders: RunFolders, seeds: list[int]) -> dict:
    """Show how far calibrated thresholds move between seeds."""
    results = {}
    for model_name in ("random_forest", "hist_gradient_boosting", "isolation_forest"):
        values = []
        for seed in seeds:
            key = job_key("core", "friday_calibrated", model_name, seed)
            record = json.loads((folders.fitted / f"{key}.json").read_text(encoding="utf-8"))
            values.append(record["thresholds"][PRIMARY_BUDGET]["threshold"])
        results[model_name] = values
    return results


def attempted_probe(data: ExperimentData, folders: RunFolders, seed: int) -> dict:
    """Score Attempted flows with models that treated them differently in training."""
    frame = data.frame
    results = {}
    for split_name in ("friday_calibrated", "time_blocked_gap120"):
        rows = data.splits[split_name].roles[TEST]
        attempted = rows[frame["attempted"].to_numpy()[rows]]
        categories = frame["Attempted Category"].to_numpy()[attempted]
        for scenario, experiment in (
            ("primary", "core"),
            ("attempted_excluded", "attempted_sensitivity"),
        ):
            for model_name in ("random_forest", "hist_gradient_boosting"):
                key = (
                    f"{experiment}__{scenario}__binary__{split_name}__{model_name}__primary"
                    f"__seed{seed}"
                )
                model, record = load_job(folders, key)
                threshold = record["thresholds"][PRIMARY_BUDGET]["threshold"]
                flagged = attack_scores(model, frame.iloc[attempted]) > threshold
                results[f"{split_name}__{scenario}__{model_name}"] = {
                    int(code): share_with_interval(flagged[categories == code])
                    for code in sorted(set(categories))
                }
    return results


def shap_groups(data: ExperimentData, rows: np.ndarray, seed: int) -> dict[str, np.ndarray]:
    """Pick balanced samples of the flows worth explaining."""
    frame = data.frame
    labels = frame["analysis_label"].to_numpy()[rows]
    lookalike = benign_pattern_mask(data, rows)
    generator = np.random.default_rng(seed)
    groups = {
        "Portscan": rows[labels == PORTSCAN],
        "DDoS": rows[labels == "DDoS"],
        "Botnet": rows[labels == "Botnet"],
        "Benign": rows[(labels == "BENIGN") & ~lookalike],
        "Lookalike benign": rows[lookalike],
    }
    return {
        name: generator.choice(group, min(SHAP_SAMPLE_PER_GROUP, len(group)), replace=False)
        for name, group in groups.items()
        if len(group)
    }


def attack_class_values(values: object) -> np.ndarray:
    """Return SHAP values for the attack class, whatever shape the library gives."""
    array = np.asarray(values)
    return array[:, :, 1] if array.ndim == 3 else array


def shap_summary(data: ExperimentData, folders: RunFolders, seed: int) -> dict:
    """Explain frozen tree models.

    SHAP splits credit between correlated features, so a single feature's value understates
    the whole group. Groups are therefore also reported, and rankings are descriptive only.
    """
    import shap

    frame = data.frame
    timing = set(timing_columns())
    results = {"shap_version": shap.__version__}
    for split_name in ("friday_calibrated", "friday_holdout"):
        rows = data.splits[split_name].roles[TEST]
        groups = shap_groups(data, rows, seed)
        for model_name in ("hist_gradient_boosting", "random_forest"):
            model, _ = load_job(folders, job_key("core", split_name, model_name, seed))
            explainer = shap.TreeExplainer(model.named_steps["model"])
            entry = {}
            for name, chosen in groups.items():
                features = model[:-1].transform(frame.iloc[chosen])
                values = attack_class_values(
                    explainer.shap_values(features, check_additivity=False)
                )
                importance = pd.Series(np.abs(values).mean(axis=0), index=features.columns)
                total = float(importance.sum())
                timing_share = float(importance[importance.index.isin(timing)].sum() / total)
                entry[name] = {
                    "rows": len(chosen),
                    "top_features": importance.sort_values(ascending=False).head(8).to_dict(),
                    "timing_share_of_attribution": timing_share,
                }
            results[f"{split_name}__{model_name}"] = entry
            print(f"  explained {split_name} {model_name}", flush=True)
    return results


def run_analysis(data: ExperimentData, settings: ModelSettings, folders: RunFolders) -> None:
    seeds = settings.run["seeds"]
    seed = seeds[0]
    results = {
        "portscan_reconciliation": reconcile_portscan_recall(data, folders, seeds),
        "timing_perturbation": timing_perturbation(data, folders, seed),
        "false_positives_by_hour": false_positives_by_hour(data, folders, seed),
        "threshold_spread": threshold_spread(folders, seeds),
        "attempted_probe": attempted_probe(data, folders, seed),
        "shap": shap_summary(data, folders, seed),
    }
    save_json(results, folders.root / "analysis.json")
