"""Independent checks behind the Milestone 5 report.

These recompute saved results another way, and test results that looked suspicious. They read
frozen models and scores, and change nothing. Test rows are used for checking only.
"""

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from nids.data.policy import PRIMARY_SCENARIO, ExperimentPolicy
from nids.data.splits import BINARY, TEST, TRAIN, VALIDATION
from nids.evaluation.metrics import threshold_for_fpr
from nids.experiments.analysis import PRIMARY_BUDGET, job_key, load_job
from nids.experiments.runner import RunFolders, scenario_data
from nids.models.estimators import attack_scores
from nids.models.pipeline import ExperimentData, fit_rows, save_json, targets
from nids.models.settings import ModelSettings

BUDGET = 0.01
SHAP_CHECK_ROWS = 200
TIE_WIDTH = 1e-12
M4_FOLDER = "m4"
REPORTED_MODELS = ("logistic_regression", "random_forest", "hist_gradient_boosting")
SCENARIOS = (
    PRIMARY_SCENARIO,
    "attempted_excluded",
    "attempted_category_specific",
    "protocol_zero_included",
)


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def primary_operating_point(folders: RunFolders, key: str) -> dict:
    return read_json(folders.evaluation / f"{key}.json")["operating_points"][PRIMARY_BUDGET]


def tie_bounds(target: np.ndarray, scores: np.ndarray, threshold: float) -> dict:
    """Count flows on the threshold, and the rates if all of them fell on either side.

    Forests average trees across threads, and the order changes the last bit of a score, so a
    flow tied with the threshold can change side between two runs of the same frozen model.
    """
    tied = np.abs(scores - threshold) <= TIE_WIDTH
    above = scores > threshold + TIE_WIDTH
    benign, attack = target == 0, target == 1
    return {
        "tied_benign": int((tied & benign).sum()),
        "tied_attack": int((tied & attack).sum()),
        "false_positives_low": int((above & benign).sum()),
        "false_positives_high": int(((above | tied) & benign).sum()),
        "true_positives_low": int((above & attack).sum()),
        "true_positives_high": int(((above | tied) & attack).sum()),
        "benign_flows": int(benign.sum()),
        "attack_flows": int(attack.sum()),
    }


def audit_scenario(data: ExperimentData, folders: RunFolders, scenario: str) -> dict:
    """Score each binary job again at full precision, and compare with the saved counts."""
    results = {}
    for path in sorted(folders.evaluation.glob(f"*__{scenario}__binary__*.json")):
        key = path.stem
        evaluation = read_json(path)
        rows = data.splits[evaluation["job"]["split"]].roles[TEST]
        target = targets(data, BINARY, rows)
        value = read_json(folders.fitted / f"{key}.json")["thresholds"][PRIMARY_BUDGET]["threshold"]
        model = joblib.load(folders.models / f"{key}.joblib")
        scores = attack_scores(model, data.frame.iloc[rows])
        flagged = scores > value
        saved = evaluation["operating_points"][PRIMARY_BUDGET]["populations"]["all_flows"]
        bounds = tie_bounds(target, scores, value)
        results[key] = {
            **bounds,
            "saved_false_positives": saved["false_positive"],
            "saved_true_positives": saved["true_positive"],
            "rescored_false_positives": int((flagged & (target == 0)).sum()),
            "rescored_true_positives": int((flagged & (target == 1)).sum()),
            "saved_within_bounds": (
                bounds["false_positives_low"]
                <= saved["false_positive"]
                <= bounds["false_positives_high"]
                and bounds["true_positives_low"]
                <= saved["true_positive"]
                <= bounds["true_positives_high"]
            ),
        }
        print(f"  audited {key}", flush=True)
    return results


def summarize_audit(jobs: dict) -> dict:
    """Reduce the job audit to what a reader needs: how far can ties move a reported rate?"""
    tied = {k: v for k, v in jobs.items() if v["tied_benign"] or v["tied_attack"]}
    moved = {
        k: v
        for k, v in jobs.items()
        if v["rescored_false_positives"] != v["saved_false_positives"]
        or v["rescored_true_positives"] != v["saved_true_positives"]
    }

    def swing(job: dict) -> float:
        return job["tied_benign"] / job["benign_flows"]

    largest = max(jobs, key=lambda key: swing(jobs[key]))
    return {
        "jobs_audited": len(jobs),
        "jobs_outside_tie_bounds": sorted(
            k for k, v in jobs.items() if not v["saved_within_bounds"]
        ),
        "jobs_with_tied_flows": len(tied),
        "jobs_changing_when_rescored": sorted(moved),
        "largest_fpr_swing": swing(jobs[largest]),
        "largest_fpr_swing_job": largest,
        "tied_jobs": tied,
    }


def reproduce_thresholds(data: ExperimentData, folders: RunFolders, seed: int) -> dict:
    """Recompute thresholds from models and calibration rows, and name the days involved."""
    frame = data.frame
    results = {}
    for split_name in ("friday_calibrated", "friday_holdout"):
        split = data.splits[split_name]
        train = fit_rows(data, BINARY, split, TRAIN)
        calibration = fit_rows(data, BINARY, split, VALIDATION)
        benign = calibration[targets(data, BINARY, calibration) == 0]
        entry = {
            "train_days": sorted(set(frame["day"].iloc[train])),
            "calibration_days": sorted(set(frame["day"].iloc[calibration])),
            "test_days": sorted(set(frame["day"].iloc[split.roles[TEST]])),
            "train_calibration_shared_rows": int(np.intersect1d(train, calibration).size),
            "calibration_benign_rows": int(len(benign)),
            "models": {},
        }
        for model_name in REPORTED_MODELS:
            model, record = load_job(folders, job_key("core", split_name, model_name, seed))
            value = threshold_for_fpr(attack_scores(model, frame.iloc[benign]), BUDGET)
            saved = record["thresholds"][PRIMARY_BUDGET]["threshold"]
            entry["models"][model_name] = {"saved": saved, "recomputed": value}
        results[split_name] = entry
    return results


def protocol_use(folders: RunFolders, seeds: list[int]) -> dict:
    """Explain identical results with and without Protocol: was it ever split on?"""
    results = {}
    for seed in seeds:
        key = job_key("core", "friday_holdout", "hist_gradient_boosting", seed)
        other = job_key(
            "protocol_ablation",
            "friday_holdout",
            "hist_gradient_boosting",
            seed,
            "primary_no_protocol",
        )
        model = joblib.load(folders.models / f"{key}.joblib")
        names = list(model[:-1].get_feature_names_out())
        protocol = names.index("Protocol")
        splits = 0
        for iteration in model.named_steps["model"]._predictors:
            for tree in iteration:
                nodes = tree.nodes
                splits += int(((nodes["feature_idx"] == protocol) & (nodes["is_leaf"] == 0)).sum())
        first = np.load(folders.scores / f"{key}.npy")
        second = np.load(folders.scores / f"{other}.npy")
        results[f"seed{seed}"] = {
            "splits_on_protocol": splits,
            "largest_score_difference": float(np.abs(first - second).max()),
        }
    return results


def threshold_fragility(data: ExperimentData, folders: RunFolders, seeds: list[int]) -> dict:
    """Measure how far Portscan recall depends on a very small threshold's exact value."""
    frame = data.frame
    results = {}
    for split_name in ("friday_calibrated", "friday_holdout"):
        rows = data.splits[split_name].roles[TEST]
        scans = frame["analysis_label"].to_numpy()[rows] == "Portscan"
        for seed in seeds:
            key = job_key("core", split_name, "hist_gradient_boosting", seed)
            threshold = read_json(folders.fitted / f"{key}.json")["thresholds"][PRIMARY_BUDGET]
            value = threshold["threshold"]
            model = joblib.load(folders.models / f"{key}.joblib")
            scores = attack_scores(model, frame.iloc[rows])
            results[f"{split_name}__seed{seed}"] = {
                "threshold": value,
                "portscan_recall": float((scores[scans] > value).mean()),
                "portscan_recall_threshold_x10": float((scores[scans] > value * 10).mean()),
                "portscan_recall_threshold_x100": float((scores[scans] > value * 100).mean()),
            }
    return results


def shap_additivity(data: ExperimentData, folders: RunFolders, seed: int) -> dict:
    """The SHAP stage skipped the library's additivity check, so test it directly here."""
    import shap

    frame = data.frame
    rows = data.splits["friday_calibrated"].roles[TEST]
    chosen = np.random.default_rng(seed).choice(rows, SHAP_CHECK_ROWS, replace=False)
    results = {}
    for model_name in ("hist_gradient_boosting", "random_forest"):
        model, _ = load_job(folders, job_key("core", "friday_calibrated", model_name, seed))
        estimator = model.named_steps["model"]
        features = model[:-1].transform(frame.iloc[chosen])
        explainer = shap.TreeExplainer(estimator)
        values = np.asarray(explainer.shap_values(features, check_additivity=False))
        base = np.ravel(explainer.expected_value)
        if values.ndim == 3:
            total = values[:, :, 1].sum(axis=1) + base[1]
            output = estimator.predict_proba(features)[:, 1]
            scale = "probability"
        else:
            total = values.sum(axis=1) + base[0]
            output = estimator.decision_function(features)
            scale = "log odds"
        results[model_name] = {
            "output_scale": scale,
            "largest_error": float(np.abs(total - output).max()),
        }
    return results


def budget_table(folders: RunFolders, seeds: list[int]) -> dict:
    """State per seed whether each model met the 1% budget on each population."""
    results = {}
    for split_name in ("friday_calibrated", "friday_holdout", "time_blocked_gap120"):
        for model_name in (*REPORTED_MODELS, "isolation_forest", "single_feature"):
            for seed in seeds:
                key = job_key("core", split_name, model_name, seed)
                if not (folders.evaluation / f"{key}.json").exists():
                    continue
                point = primary_operating_point(folders, key)
                groups = point["populations"]
                rates = {
                    "overall": groups["all_flows"]["false_positive_rate"],
                    "true_benign": groups["excluding_attempted"]["false_positive_rate"],
                    "tcp": groups["tcp"]["false_positive_rate"],
                }
                results[key] = {
                    "validation_fpr": point["validation_fpr"],
                    "recall": groups["all_flows"]["recall"],
                    **rates,
                    "within_budget": {name: rate <= BUDGET for name, rate in rates.items()},
                }
    return results


def false_positive_sources(folders: RunFolders, seeds: list[int]) -> dict:
    """Split Friday false positives into Attempted, reverse and confirmed benign flows."""
    results = {}
    for split_name in ("friday_calibrated", "friday_holdout"):
        for model_name in ("random_forest", "hist_gradient_boosting"):
            for seed in seeds:
                key = job_key("core", split_name, model_name, seed)
                point = primary_operating_point(folders, key)
                sources = point["false_positives"]
                botnet = point["per_label"]["Botnet"]
                all_flows = point["populations"]["all_flows"]
                results[f"{split_name}__{model_name}__seed{seed}"] = {
                    "false_positives": all_flows["false_positive"],
                    "true_benign": sources["true_benign"],
                    "attempted": sources["attempted_relabelled_benign"],
                    "reverse_scan_flows": sources["reverse_scan_flows"],
                    "top_destination_ports": sources["top_destination_ports"],
                    "confirmed_botnet": {k: botnet[k] for k in ("flows", "flagged")},
                    "precision_at_base_rate": all_flows["precision_at_base_rate"],
                }
    return results


def summary_row(record: dict) -> dict:
    if "operating_points" not in record:
        return {"macro_f1": record["macro_f1"], "balanced_accuracy": record["balanced_accuracy"]}
    groups = record["operating_points"][PRIMARY_BUDGET]["populations"]
    all_flows = groups["all_flows"]
    return {
        "pr_auc": record["pr_auc"]["all_flows"],
        "recall": all_flows["recall"],
        "f1": all_flows["f1"],
        "fpr_overall": all_flows["false_positive_rate"],
        "fpr_tcp": groups["tcp"]["false_positive_rate"],
    }


def historical_comparison(folders: RunFolders, seed: int) -> dict:
    """Put preserved M4 results beside their M5 corrections. M4 files are only read."""
    m4 = folders.root.parent / M4_FOLDER / "evaluation"
    model = "logistic_regression"
    pairs = {
        "lr_random": (
            f"binary__random__{model}__train__seed{seed}",
            job_key("core", "random", model, seed),
        ),
        "lr_time_blocked": (
            f"binary__time_blocked_gap120__{model}__train__seed{seed}",
            job_key("core", "time_blocked_gap120", model, seed),
        ),
        "lr_multiclass": (
            f"multiclass__time_blocked_gap120__{model}__train__seed{seed}",
            f"multiclass__primary__multiclass__time_blocked_gap120__{model}__primary__seed{seed}",
        ),
    }
    for name in (*REPORTED_MODELS, "isolation_forest"):
        pairs[f"friday_refit_vs_calibrated__{name}"] = (
            f"binary__friday_holdout__{name}__refit__seed{seed}",
            job_key("core", "friday_calibrated", name, seed),
        )
        pairs[f"friday_train_vs_holdout__{name}"] = (
            f"binary__friday_holdout__{name}__train__seed{seed}",
            job_key("core", "friday_holdout", name, seed),
        )
    return {
        name: {
            "m4": summary_row(read_json(m4 / f"{old}.json")),
            "m5": summary_row(read_json(folders.evaluation / f"{new}.json")),
        }
        for name, (old, new) in pairs.items()
    }


def refit_means(folders: RunFolders, seeds: list[int]) -> dict:
    """Compare seed means for M4's refit models and M5's calibrated models."""
    m4 = folders.root.parent / M4_FOLDER / "evaluation"
    results = {}
    for name in ("random_forest", "hist_gradient_boosting", "isolation_forest"):
        old = [
            summary_row(read_json(m4 / f"binary__friday_holdout__{name}__refit__seed{seed}.json"))
            for seed in seeds
        ]
        new = [
            summary_row(
                read_json(
                    folders.evaluation / f"{job_key('core', 'friday_calibrated', name, seed)}.json"
                )
            )
            for seed in seeds
        ]
        results[name] = {
            label: {key: float(np.mean([row[key] for row in rows])) for key in rows[0]}
            for label, rows in (("m4_refit", old), ("m5_calibrated", new))
        }
    return results


def selection_changes(folders: RunFolders) -> dict:
    """Compare Friday parameter choices between milestones, and expose any exact ties."""
    m4 = folders.root.parent / M4_FOLDER / "selection"
    results = {}
    for path in sorted(folders.selection.glob("binary__friday__*.json")):
        model = path.stem.split("__")[-1]
        current = read_json(path)
        old = read_json(m4 / f"binary__friday_holdout__{model}.json")
        scores = [trial["window_scores"] for trial in current["trials"]]
        ties = [name for name in scores[0] if len({s[name] for s in scores}) == 1]
        results[model] = {
            "m4_choice": old["chosen_params"],
            "m5_choice": current["chosen_params"],
            "same_choice": old["chosen_params"] == current["chosen_params"],
            "windows_with_exact_tie": ties if len(scores) > 1 else [],
        }
    return results


def run_checks(
    frame: pd.DataFrame,
    policy: ExperimentPolicy,
    settings: ModelSettings,
    folders: RunFolders,
    config,
) -> dict:
    seeds = settings.run["seeds"]
    seed = seeds[0]
    jobs = {}
    for scenario in SCENARIOS:
        data = scenario_data(frame, policy, settings, config.seed, scenario)
        jobs |= audit_scenario(data, folders, scenario)
    data = scenario_data(frame, policy, settings, config.seed, PRIMARY_SCENARIO)
    results = {
        "rescoring_audit": summarize_audit(jobs),
        "threshold_reproduction": reproduce_thresholds(data, folders, seed),
        "protocol_use": protocol_use(folders, seeds),
        "threshold_fragility": threshold_fragility(data, folders, seeds),
        "shap_additivity": shap_additivity(data, folders, seed),
        "budget_table": budget_table(folders, seeds),
        "false_positive_sources": false_positive_sources(folders, seeds),
        "historical_comparison": historical_comparison(folders, seed),
        "refit_means": refit_means(folders, seeds),
        "selection_changes": selection_changes(folders),
    }
    save_json(results, folders.root / "evidence_checks.json")
    return results
