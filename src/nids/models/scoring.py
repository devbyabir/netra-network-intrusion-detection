"""Deterministic attack scores.

scikit-learn's forest adds each tree's output as its thread finishes. Floating-point addition
depends on order, so the same model can give scores differing in the last bit, and a flow tied with
a threshold can then change side. Here the sum always follows the order of the trees.

Scores are never rounded: rounding would hide ties, not settle them. Saved model files are not
changed, because any setting altered here applies only to the copy in memory.
"""

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from nids.models.estimators import BenignOnlyIsolationForest, attack_scores

DEFAULT_CHUNK_ROWS = 65536
FOREST_INPUT_DTYPE = np.float32


def forest_input(model: Pipeline, features: pd.DataFrame) -> np.ndarray:
    """Prepare rows as the forest's own prediction path does."""
    return np.ascontiguousarray(model[:-1].transform(features), dtype=FOREST_INPUT_DTYPE)


def tree_probabilities(model: Pipeline, values: np.ndarray, threads: int) -> list[np.ndarray]:
    """Return each tree's attack probability, in tree order whatever the thread count."""
    forest = model.named_steps["model"]
    column = list(forest.classes_).index(1)
    outputs = Parallel(n_jobs=threads, prefer="threads")(
        delayed(tree.predict_proba)(values, check_input=False) for tree in forest.estimators_
    )
    return [output[:, column] for output in outputs]


def fixed_order_forest_scores(
    model: Pipeline,
    features: pd.DataFrame,
    threads: int = 1,
    chunk_rows: int = DEFAULT_CHUNK_ROWS,
) -> np.ndarray:
    """Average trees in a fixed order. Threads only compute; they never affect the sum."""
    values = forest_input(model, features)
    tree_count = len(model.named_steps["model"].estimators_)
    scores = np.zeros(len(values))
    for start in range(0, len(values), chunk_rows):
        part = np.zeros(min(chunk_rows, len(values) - start))
        for probabilities in tree_probabilities(model, values[start : start + chunk_rows], threads):
            part += probabilities
        scores[start : start + len(part)] = part / tree_count
    return scores


def linear_input(model: Pipeline, features: pd.DataFrame) -> np.ndarray:
    return np.asarray(model[:-1].transform(features), dtype=np.float64)


def fixed_order_linear_decision(estimator, values: np.ndarray) -> np.ndarray:
    """Add feature terms one at a time, in column order, after starting from the intercept.

    The library uses a matrix product, whose summation order depends on thread count and block
    shape. This sum depends on neither. Binary models give one value per row, as the library does.
    """
    weights = np.atleast_2d(estimator.coef_)
    decision = np.tile(estimator.intercept_, (len(values), 1)).astype(np.float64)
    for column in range(weights.shape[1]):
        decision += values[:, column : column + 1] * weights[:, column]
    return decision[:, 0] if weights.shape[0] == 1 else decision


def fixed_order_linear_scores(model: Pipeline, features: pd.DataFrame) -> np.ndarray:
    """Return Logistic Regression's attack probability from the fixed-order sum."""
    decision = fixed_order_linear_decision(
        model.named_steps["model"], linear_input(model, features)
    )
    with np.errstate(over="ignore"):
        return 1.0 / (1.0 + np.exp(-decision))


def single_thread_scores(model: Pipeline, features: pd.DataFrame) -> np.ndarray:
    """Score with the library's own code on one thread, on the copy in memory."""
    estimator = model.named_steps["model"]
    if isinstance(estimator, BenignOnlyIsolationForest):
        estimator.forest_.n_jobs = 1
    elif isinstance(estimator, RandomForestClassifier):
        estimator.n_jobs = 1
    return attack_scores(model, features)


def deterministic_scores(model: Pipeline, features: pd.DataFrame, threads: int = 1) -> np.ndarray:
    """Return scores that do not depend on thread timing, for any model in this project."""
    estimator = model.named_steps["model"]
    if isinstance(estimator, RandomForestClassifier):
        return fixed_order_forest_scores(model, features, threads)
    if isinstance(estimator, LogisticRegression):
        return fixed_order_linear_scores(model, features)
    return single_thread_scores(model, features)


def scoring_method_name(model: Pipeline) -> str:
    """Name the method each model uses, so results can always state it."""
    estimator = model.named_steps["model"]
    if isinstance(estimator, RandomForestClassifier):
        return "fixed_order_forest"
    if isinstance(estimator, LogisticRegression):
        return "fixed_order_linear"
    if isinstance(estimator, BenignOnlyIsolationForest):
        return "library_single_thread"
    return "library"
