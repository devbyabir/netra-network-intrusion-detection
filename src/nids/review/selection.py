"""Test how far M5's Friday parameter choices depend on the saturated late-Thursday window.

17,942 of that window's 17,979 attacks are one label, and its training rows hold the same attack
run. These variants ask whether a fairer selection rule would choose differently. They use training
and validation rows only, and M5's selection records are read but never changed.
"""

import tomllib
from pathlib import Path

import numpy as np

from nids.data.policy import PRIMARY_SCENARIO
from nids.data.splits import BINARY, TEST
from nids.evaluation.metrics import pr_auc
from nids.experiments.plan import Job
from nids.experiments.runner import RunFolders, fit_pipeline, window_rows
from nids.models.estimators import attack_scores
from nids.models.pipeline import ExperimentData, SelectionIntegrityError
from nids.models.settings import ModelSettings
from nids.review.common import PROJECT_ROOT, read_json, write_json

CONFIG_PATH = PROJECT_ROOT / "configs" / "selection_sensitivity.toml"
BENIGN = "BENIGN"


def load_selection_config(path: Path = CONFIG_PATH) -> dict:
    with path.open("rb") as file:
        return tomllib.load(file)


def forbid_test_rows(data: ExperimentData, *row_sets: np.ndarray) -> None:
    """Stop if any row belongs to a test day. Selection must never see Friday."""
    test_days = set(data.frame["day"].iloc[data.splits["friday_holdout"].roles[TEST]])
    days = data.frame["day"].to_numpy()
    for rows in row_sets:
        if set(days[rows]) & test_days:
            raise SelectionIntegrityError("A selection variant reached a test day.")


def selection_windows(data: ExperimentData, settings: ModelSettings, config: dict) -> list[dict]:
    """Return M5's three windows, plus the variant holding out late Thursday's main label."""
    windows = []
    labels = data.frame["analysis_label"].to_numpy()
    for window in settings.raw["selection"]["friday"]["windows"]:
        train, validation = window_rows(data, window)
        windows.append({"name": window["name"], "train": train, "validation": validation})
        if window["name"] == config["held_out_window"]["source"]:
            held_out = config["held_out_window"]["held_out_labels"]
            windows.append(
                {
                    "name": config["held_out_window"]["name"],
                    "train": train[~np.isin(labels[train], held_out)],
                    "validation": validation,
                }
            )
    for window in windows:
        forbid_test_rows(data, window["train"], window["validation"])
    return windows


def family_pr_aucs(
    labels: np.ndarray, target: np.ndarray, scores: np.ndarray, minimum: int
) -> dict:
    """Score each attack label against benign flows, so one large family cannot dominate."""
    benign = labels == BENIGN
    results = {}
    for label in sorted(set(labels[target == 1])):
        chosen = labels == label
        if chosen.sum() >= minimum:
            rows = benign | chosen
            results[str(label)] = pr_auc(chosen[rows].astype(int), scores[rows])
    return results


def score_candidate(
    data: ExperimentData,
    settings: ModelSettings,
    window: dict,
    model_name: str,
    params: dict,
    seed: int,
    minimum: int,
) -> dict:
    target = data.frame["binary_target"].to_numpy()
    labels = data.frame["analysis_label"].to_numpy()
    train, validation = window["train"], window["validation"]
    if target[train].max() == 0:
        return {"pooled": None, "families": {}}
    job = Job("selection", PRIMARY_SCENARIO, BINARY, "friday", model_name, data.feature_set, seed)
    model, _, _ = fit_pipeline(data, settings, job, params, train, target[train])
    scores = attack_scores(model, data.frame.iloc[validation])
    return {
        "pooled": pr_auc(target[validation], scores),
        "families": family_pr_aucs(labels[validation], target[validation], scores, minimum),
    }


def mean_of(values: list) -> float | None:
    known = [value for value in values if value is not None]
    return float(np.mean(known)) if known else None


def best_candidate(scores: dict[str, float | None]) -> dict:
    """Name the best candidate, and report a tie instead of hiding it."""
    known = {name: value for name, value in scores.items() if value is not None}
    top = max(known.values())
    winners = sorted(name for name, value in known.items() if value == top)
    return {"choice": winners[0] if len(winners) == 1 else None, "tied": winners, "scores": known}


def rank_scores(per_window: dict[str, dict[str, float | None]]) -> dict[str, float]:
    """Average each candidate's rank across windows. 1 is best, and ties share a rank."""
    totals: dict[str, list[float]] = {}
    for scores in per_window.values():
        known = {name: value for name, value in scores.items() if value is not None}
        for name, value in known.items():
            better = sum(other > value for other in known.values())
            equal = sum(other == value for other in known.values())
            totals.setdefault(name, []).append(better + (equal + 1) / 2)
    return {name: -float(np.mean(ranks)) for name, ranks in totals.items()}


def candidate_name(params: dict) -> str:
    return str(sorted(params.items()))


def variant_outcomes(
    trials: dict, base_windows: list[str], held_out_name: str, source: str
) -> dict:
    """Apply each selection rule to one seed's candidate scores."""
    names = list(trials)

    def pooled(window: str) -> dict:
        return {name: trials[name][window]["pooled"] for name in names}

    def by_window(windows: list[str]) -> dict:
        return {name: mean_of([trials[name][w]["pooled"] for w in windows]) for name in names}

    transfer = [w for w in base_windows if w != source]
    replaced = [held_out_name if w == source else w for w in base_windows]

    def family_mean(name: str, windows: list[str]) -> float | None:
        return mean_of([v for w in windows for v in trials[name][w]["families"].values()])

    return {
        "m5_rule_three_windows": best_candidate(by_window(base_windows)),
        "drop_late_thursday": best_candidate(by_window(transfer)),
        "held_out_late_thursday": best_candidate(by_window(replaced)),
        "per_family_mean": best_candidate({n: family_mean(n, replaced) for n in names}),
        "rank_aggregation": best_candidate(rank_scores({w: pooled(w) for w in replaced})),
    }


def run_selection_sensitivity(
    data: ExperimentData, settings: ModelSettings, folders: RunFolders, output: Path
) -> dict:
    config = load_selection_config()
    run = config["run"]
    windows = selection_windows(data, settings, config)
    held_out_name = config["held_out_window"]["name"]
    source = config["held_out_window"]["source"]
    base_windows = [w["name"] for w in windows if w["name"] != held_out_name]
    results = {"windows": _window_support(data, windows), "models": {}}
    for model_name in run["models"]:
        frozen = read_json(folders.selection / f"binary__friday__{model_name}.json")
        seeds = run["seeds"][:1] if model_name in run["single_seed_models"] else run["seeds"]
        per_seed = {}
        for seed in seeds:
            trials = {}
            for params in settings.parameter_grid(model_name):
                trials[candidate_name(params)] = {
                    window["name"]: score_candidate(
                        data,
                        settings,
                        window,
                        model_name,
                        params,
                        seed,
                        run["minimum_family_flows"],
                    )
                    for window in windows
                }
                print(f"  {model_name} seed {seed} {params}", flush=True)
            per_seed[str(seed)] = {
                "trials": trials,
                "outcomes": variant_outcomes(trials, base_windows, held_out_name, source),
            }
        results["models"][model_name] = {
            "m5_choice": candidate_name(frozen["chosen_params"]),
            "reproduces_m5_seed_42": _reproduces(frozen, per_seed[str(run["seeds"][0])]["trials"]),
            "seeds": per_seed,
        }
        write_json(results, output)
    return results


def _window_support(data: ExperimentData, windows: list[dict]) -> dict:
    labels = data.frame["analysis_label"].to_numpy()

    def counts(rows: np.ndarray) -> dict:
        values, totals = np.unique(labels[rows], return_counts=True)
        return {str(v): int(t) for v, t in zip(values, totals, strict=True)}

    return {
        window["name"]: {
            "train": counts(window["train"]),
            "validation": counts(window["validation"]),
        }
        for window in windows
    }


def _reproduces(frozen: dict, trials: dict) -> bool:
    """Check seed 42's scores on M5's own windows against the frozen record, exactly."""
    for trial in frozen["trials"]:
        repeated = trials[candidate_name(trial["params"])]
        for window, score in trial["window_scores"].items():
            if repeated[window]["pooled"] != score:
                return False
    return True
