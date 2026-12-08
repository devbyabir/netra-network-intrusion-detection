"""Load the experiment policy: how flows are treated, split and scored.

Keeping these decisions in one reviewed file means no rule is buried in code, and each
run can prove which rules it used.
"""

import tomllib
from dataclasses import dataclass
from pathlib import Path

from nids.config import PROJECT_ROOT, ConfigError
from nids.data.schema import ATTEMPTED_CATEGORIES, DAY_DATES

DEFAULT_POLICY_PATH = PROJECT_ROOT / "configs" / "experiment.toml"
PRIMARY_SCENARIO = "primary"

ATTEMPTED_RELABEL_BENIGN = "relabel_benign"
ATTEMPTED_EXCLUDE = "exclude"
ATTEMPTED_CATEGORY_SPECIFIC = "category_specific"
ATTEMPTED_POLICIES = (
    ATTEMPTED_RELABEL_BENIGN,
    ATTEMPTED_EXCLUDE,
    ATTEMPTED_CATEGORY_SPECIFIC,
)
PROTOCOL_ZERO_POLICIES = ("exclude", "include")


@dataclass(frozen=True)
class Scenario:
    name: str
    attempted: str
    protocol_zero: str
    attack_categories: tuple[int, ...] = ()


@dataclass(frozen=True)
class SplitSettings:
    train_share: float
    validation_share: float
    default_gap_seconds: int
    gap_sensitivity_seconds: tuple[int, ...]
    train_days: tuple[str, ...]
    validation_days: tuple[str, ...]
    test_days: tuple[str, ...]
    calibration_share: float = 0.25


@dataclass(frozen=True)
class ExperimentPolicy:
    scenarios: dict[str, Scenario]
    primary_feature_set: str
    splits: SplitSettings
    min_test_flows: int
    low_confidence_flows: int
    joint_holdouts: tuple[tuple[str, ...], ...]
    raw: dict  # The parsed file, hashed into each run's manifest.


def _parse_scenario(name: str, section: dict) -> Scenario:
    attempted = section.get("attempted")
    if attempted not in ATTEMPTED_POLICIES:
        raise ConfigError(f"Scenario {name}: unknown attempted policy {attempted!r}.")
    protocol_zero = section.get("protocol_zero")
    if protocol_zero not in PROTOCOL_ZERO_POLICIES:
        raise ConfigError(f"Scenario {name}: unknown protocol_zero policy {protocol_zero!r}.")

    categories = tuple(section.get("attack_categories", ()))
    unknown = [code for code in categories if code not in ATTEMPTED_CATEGORIES]
    if unknown:
        raise ConfigError(f"Scenario {name}: unknown Attempted categories {unknown}.")
    if (attempted == ATTEMPTED_CATEGORY_SPECIFIC) != bool(categories):
        raise ConfigError(
            f"Scenario {name}: attack_categories must be set only for category_specific."
        )
    return Scenario(name, attempted, protocol_zero, categories)


def _parse_splits(section: dict) -> SplitSettings:
    train_share = section["train_share"]
    validation_share = section["validation_share"]
    if train_share <= 0 or validation_share <= 0 or train_share + validation_share >= 1:
        raise ConfigError("Split shares must be positive and leave room for a test set.")

    settings = SplitSettings(
        train_share=train_share,
        validation_share=validation_share,
        default_gap_seconds=section["default_gap_seconds"],
        gap_sensitivity_seconds=tuple(section["gap_sensitivity_seconds"]),
        train_days=tuple(section["train_days"]),
        validation_days=tuple(section["validation_days"]),
        test_days=tuple(section["test_days"]),
        calibration_share=section.get("calibration_share", 0.25),
    )
    days = settings.train_days + settings.validation_days + settings.test_days
    unknown = [day for day in days if day not in DAY_DATES]
    if unknown:
        raise ConfigError(f"Unknown days in split settings: {unknown}.")
    if len(days) != len(set(days)):
        raise ConfigError("A day cannot belong to more than one split role.")

    # Day order must follow capture order, so the test day is always the latest.
    order = list(DAY_DATES)
    if max(order.index(d) for d in settings.train_days + settings.validation_days) >= min(
        order.index(d) for d in settings.test_days
    ):
        raise ConfigError("Test days must come after all training and validation days.")
    return settings


def load_policy(path: Path = DEFAULT_POLICY_PATH) -> ExperimentPolicy:
    """Read and validate the policy file."""
    path = Path(path)
    try:
        with path.open("rb") as file:
            raw = tomllib.load(file)
    except FileNotFoundError as error:
        raise ConfigError(f"Policy file not found: {path}") from error
    except tomllib.TOMLDecodeError as error:
        raise ConfigError(f"Policy file is not valid TOML: {path}: {error}") from error

    try:
        scenarios = {
            name: _parse_scenario(name, section) for name, section in raw["scenarios"].items()
        }
        if PRIMARY_SCENARIO not in scenarios:
            raise ConfigError(f"The policy must define a {PRIMARY_SCENARIO!r} scenario.")
        return ExperimentPolicy(
            scenarios=scenarios,
            primary_feature_set=raw["features"]["primary_set"],
            splits=_parse_splits(raw["splits"]),
            min_test_flows=raw["multiclass"]["min_test_flows"],
            low_confidence_flows=raw["multiclass"]["low_confidence_flows"],
            joint_holdouts=tuple(tuple(g) for g in raw["leave_family_out"]["joint_holdouts"]),
            raw=raw,
        )
    except KeyError as error:
        raise ConfigError(f"Missing policy setting: {error}") from error
