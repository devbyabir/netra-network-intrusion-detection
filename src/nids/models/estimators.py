"""Build the six baseline models.

Each model sits inside one scikit-learn Pipeline with its preprocessing, so anything learned
from data, such as a fill value or a scale, comes only from the rows passed to `fit`.
"""

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import (
    HistGradientBoostingClassifier,
    IsolationForest,
    RandomForestClassifier,
)
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier

from nids.data.features import build_preprocessor
from nids.data.splits import BINARY


class SingleFeatureBaseline(ClassifierMixin, BaseEstimator):
    """Use the one feature that best separates the training classes in a small tree.

    The feature is chosen from training rows alone. A strong score here shows how far a
    single column can go, which is a warning sign about the dataset.
    """

    def __init__(self, max_depth: int = 3, selection_sample_rows: int = 200000, seed: int = 0):
        self.max_depth = max_depth
        self.selection_sample_rows = selection_sample_rows
        self.seed = seed

    def _tree(self) -> DecisionTreeClassifier:
        return DecisionTreeClassifier(
            max_depth=self.max_depth, class_weight="balanced", random_state=self.seed
        )

    def fit(self, features: pd.DataFrame, target):
        target = np.asarray(target)
        generator = np.random.default_rng(self.seed)
        rows = min(self.selection_sample_rows, len(features))
        sample = np.sort(generator.choice(len(features), size=rows, replace=False))
        scores = {}
        for column in features.columns:
            values = features[[column]].iloc[sample]
            tree = self._tree().fit(values, target[sample])
            scores[column] = balanced_accuracy_score(target[sample], tree.predict(values))
        self.selected_feature_ = max(scores, key=scores.get)
        self.selection_score_ = float(scores[self.selected_feature_])
        self.tree_ = self._tree().fit(features[[self.selected_feature_]], target)
        self.classes_ = self.tree_.classes_
        return self

    def predict(self, features: pd.DataFrame) -> np.ndarray:
        return self.tree_.predict(features[[self.selected_feature_]])

    def predict_proba(self, features: pd.DataFrame) -> np.ndarray:
        return self.tree_.predict_proba(features[[self.selected_feature_]])


class BenignOnlyIsolationForest(BaseEstimator):
    """Fit an Isolation Forest on benign training rows only.

    The forest never sees an attack. Labels are used for one purpose: choosing which rows
    count as normal. This makes it a one-class detector, not a fully unsupervised one.
    """

    def __init__(self, n_estimators=100, max_samples=256, n_jobs=None, seed=0):
        self.n_estimators = n_estimators
        self.max_samples = max_samples
        self.n_jobs = n_jobs
        self.seed = seed

    def fit(self, features: pd.DataFrame, target):
        benign = np.asarray(target) == 0
        self.forest_ = IsolationForest(
            n_estimators=self.n_estimators,
            max_samples=self.max_samples,
            n_jobs=self.n_jobs,
            random_state=self.seed,
        ).fit(features[benign])
        return self

    def anomaly_score(self, features: pd.DataFrame) -> np.ndarray:
        return -self.forest_.score_samples(features)


def build_estimator(name: str, task: str, params: dict, settings: dict, seed: int) -> BaseEstimator:
    """Create one untrained model."""
    if name == "majority_class":
        return DummyClassifier(strategy="most_frequent")
    if name == "single_feature":
        depth_key = "binary_max_depth" if task == BINARY else "multiclass_max_depth"
        return SingleFeatureBaseline(settings[depth_key], settings["selection_sample_rows"], seed)
    if name == "logistic_regression":
        return LogisticRegression(random_state=seed, **params)
    if name == "random_forest":
        return RandomForestClassifier(random_state=seed, **params)
    if name == "hist_gradient_boosting":
        return HistGradientBoostingClassifier(random_state=seed, **params)
    if name == "isolation_forest":
        return BenignOnlyIsolationForest(seed=seed, **params)
    raise ValueError(f"Unknown model: {name!r}")


def build_model(
    name: str, task: str, params: dict, settings: dict, seed: int, feature_set: str
) -> Pipeline:
    """Create a full pipeline of preprocessing and model."""
    preprocessor = build_preprocessor(feature_set, linear=name == "logistic_regression")
    return Pipeline(
        [*preprocessor.steps, ("model", build_estimator(name, task, params, settings, seed))]
    )


def attack_scores(model: Pipeline, features: pd.DataFrame) -> np.ndarray:
    """Return a score where higher means more likely to be an attack."""
    estimator = model.named_steps["model"]
    if isinstance(estimator, BenignOnlyIsolationForest):
        return estimator.anomaly_score(model[:-1].transform(features))
    probabilities = model.predict_proba(features)
    classes = list(estimator.classes_)
    if 1 not in classes:
        return np.zeros(len(features))
    return probabilities[:, classes.index(1)]


def fit_details(model: Pipeline) -> dict:
    """Record facts about a fitted model that a reader needs to trust it."""
    estimator = model.named_steps["model"]
    details = {}
    if isinstance(estimator, SingleFeatureBaseline):
        details["selected_feature"] = estimator.selected_feature_
        details["selection_score"] = estimator.selection_score_
    if isinstance(estimator, LogisticRegression):
        iterations = int(np.max(estimator.n_iter_))
        details["iterations"] = iterations
        details["converged"] = iterations < estimator.max_iter
    return details
