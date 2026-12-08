"""Explicit feature sets and the shared preprocessing pipeline.

Feature sets are fixed lists written down in advance. None is chosen by looking at labels,
so no feature decision can be influenced by the Friday test data.
"""

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from nids.data.schema import IDENTIFIER_COLUMNS, TARGET_COLUMNS, feature_columns, timing_columns

# Testbed choices, not attack behaviour.
PORT_FEATURES = ("Dst Port",)
# -1 on 99.97% of rows, and already implied by Protocol.
ICMP_FEATURES = ("ICMP Code", "ICMP Type")
# Correlation 1.00000 with a feature that is kept.
REDUNDANT_FEATURES = ("Fwd Segment Size Avg", "Bwd Segment Size Avg", "Average Packet Size")
# Fingerprints of the scanning tool or operating system.
FINGERPRINT_FEATURES = ("FWD Init Win Bytes", "Bwd Init Win Bytes", "Fwd Seg Size Min")
PROTOCOL_FEATURES = ("Protocol",)

FEATURE_SET_EXCLUSIONS = {
    "reference": (),
    "primary": PORT_FEATURES + ICMP_FEATURES + REDUNDANT_FEATURES,
    "primary_no_protocol": PORT_FEATURES + ICMP_FEATURES + REDUNDANT_FEATURES + PROTOCOL_FEATURES,
    "strict": PORT_FEATURES + ICMP_FEATURES + REDUNDANT_FEATURES + FINGERPRINT_FEATURES,
    # Ablation sets. They test which information a result depends on.
    "with_destination_port": ICMP_FEATURES + REDUNDANT_FEATURES,
    "no_timing": PORT_FEATURES + ICMP_FEATURES + REDUNDANT_FEATURES + tuple(timing_columns()),
    "timing_only": tuple(column for column in feature_columns() if column not in timing_columns()),
}


class FeatureSchemaError(ValueError):
    """Raised when input does not match the expected features."""


def get_feature_columns(feature_set: str) -> list[str]:
    """Return a feature set's columns in schema order."""
    if feature_set not in FEATURE_SET_EXCLUSIONS:
        raise FeatureSchemaError(f"Unknown feature set: {feature_set!r}.")
    excluded = set(FEATURE_SET_EXCLUSIONS[feature_set])
    return [column for column in feature_columns() if column not in excluded]


def structural_columns(feature_set: str) -> list[str]:
    """Return a set's non-timing columns, used to recognize repeated flow patterns."""
    timing = set(timing_columns())
    return [column for column in get_feature_columns(feature_set) if column not in timing]


def validate_features(frame: pd.DataFrame, columns: list[str]) -> None:
    """Fail clearly if a table cannot supply these features.

    Training and inference both call this, so a mismatch stops a run instead of silently
    feeding wrong values to a model.
    """
    forbidden = sorted(set(columns) & (set(IDENTIFIER_COLUMNS) | set(TARGET_COLUMNS)))
    if forbidden:
        raise FeatureSchemaError(f"Identifier or target columns used as features: {forbidden}")
    missing = sorted(set(columns) - set(frame.columns))
    if missing:
        raise FeatureSchemaError(f"Input is missing features: {missing}")
    non_numeric = [c for c in columns if not pd.api.types.is_numeric_dtype(frame[c])]
    if non_numeric:
        raise FeatureSchemaError(f"Non-numeric features: {non_numeric}")


class FeatureSelector(TransformerMixin, BaseEstimator):
    """Select a fixed feature list, validating input every time."""

    def __init__(self, columns: list[str]):
        self.columns = columns

    def fit(self, frame: pd.DataFrame, target=None):
        validate_features(frame, self.columns)
        return self

    def transform(self, frame: pd.DataFrame) -> pd.DataFrame:
        validate_features(frame, self.columns)
        return frame[self.columns]

    def get_feature_names_out(self, input_features=None):
        return list(self.columns)


class LinearFeatures(TransformerMixin, BaseEstimator):
    """Reshape features for a linear model.

    Flow features span many orders of magnitude, so a signed log keeps huge values from
    dominating. Protocol is a category, not a quantity, so it becomes indicator columns.
    """

    PROTOCOLS = {"is_tcp": 6, "is_udp": 17, "is_icmp": 1}

    def fit(self, frame: pd.DataFrame, target=None):
        self.input_columns_ = list(frame.columns)
        return self

    def transform(self, frame: pd.DataFrame) -> pd.DataFrame:
        numeric = frame.drop(columns=["Protocol"], errors="ignore")
        result = np.sign(numeric) * np.log1p(np.abs(numeric))
        if "Protocol" in frame.columns:
            for name, value in self.PROTOCOLS.items():
                result[name] = (frame["Protocol"] == value).astype("float64")
        return result

    def get_feature_names_out(self, input_features=None):
        columns = self.input_columns_ if input_features is None else list(input_features)
        names = [name for name in columns if name != "Protocol"]
        if "Protocol" in columns:
            names += list(self.PROTOCOLS)
        return np.array(names, dtype=object)


def build_preprocessor(feature_set: str, scale: bool = False, linear: bool = False) -> Pipeline:
    """Build the pipeline shared by training and inference.

    A model is added as a later pipeline step, so fitting the pipeline on training rows
    means the fill values and scaling can never learn from validation or test rows.
    """
    steps = [
        ("select", FeatureSelector(get_feature_columns(feature_set))),
        ("impute", SimpleImputer(strategy="median", keep_empty_features=True)),
    ]
    if linear:
        steps.append(("linear", LinearFeatures()))
    if scale or linear:
        steps.append(("scale", StandardScaler()))
    return Pipeline(steps).set_output(transform="pandas")
