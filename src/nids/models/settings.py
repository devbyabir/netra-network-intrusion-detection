"""Load the model experiment settings and list the planned experiments."""

import itertools
import tomllib
from dataclasses import dataclass
from pathlib import Path

from nids.config import PROJECT_ROOT, ConfigError
from nids.data.splits import BINARY, MULTICLASS

DEFAULT_SETTINGS_PATH = PROJECT_ROOT / "configs" / "models.toml"
TRAIN_VARIANT = "train"
REFIT_VARIANT = "refit"


@dataclass(frozen=True)
class ModelSettings:
    raw: dict

    @property
    def run(self) -> dict:
        return self.raw["run"]

    @property
    def gap_sensitivity(self) -> dict:
        return self.raw["gap_sensitivity"]

    def model(self, name: str) -> dict:
        return self.raw["models"][name]

    def models_for(self, task: str) -> list[str]:
        return [name for name, item in self.raw["models"].items() if task in item["tasks"]]

    def seeds_for(self, split_name: str) -> list[int]:
        if split_name in self.run["reference_splits"]:
            return self.run["reference_seeds"]
        return self.run["seeds"]

    def parameter_grid(self, name: str) -> list[dict]:
        """List every parameter combination for a model."""
        item = self.model(name)
        fixed = item.get("fixed", {})
        grid = item.get("grid", {})
        combinations = itertools.product(*grid.values())
        return [{**fixed, **dict(zip(grid, values, strict=True))} for values in combinations]


def load_settings(path: Path = DEFAULT_SETTINGS_PATH) -> ModelSettings:
    path = Path(path)
    try:
        with path.open("rb") as file:
            raw = tomllib.load(file)
    except FileNotFoundError as error:
        raise ConfigError(f"Model settings not found: {path}") from error
    except tomllib.TOMLDecodeError as error:
        raise ConfigError(f"Model settings are not valid TOML: {path}: {error}") from error

    budgets = raw["run"]["fpr_budgets"]
    if raw["run"]["primary_fpr_budget"] not in budgets:
        raise ConfigError("primary_fpr_budget must be one of fpr_budgets.")
    return ModelSettings(raw)


@dataclass(frozen=True)
class Experiment:
    """One fitted model. Its key names all of its saved files."""

    task: str
    split: str
    model: str
    seed: int
    variant: str = TRAIN_VARIANT

    @property
    def key(self) -> str:
        return f"{self.task}__{self.split}__{self.model}__{self.variant}__seed{self.seed}"

    @property
    def selection_key(self) -> str:
        return f"{self.task}__{self.split}__{self.model}"


def planned_tuning(settings: ModelSettings) -> list[tuple[str, str, str]]:
    """List every task, split and model that needs parameter selection."""
    plans = []
    for split in settings.run["binary_splits"]:
        plans += [(BINARY, split, model) for model in settings.models_for(BINARY)]
    for split in settings.run["multiclass_splits"]:
        plans += [(MULTICLASS, split, model) for model in settings.models_for(MULTICLASS)]
    return plans


def planned_experiments(settings: ModelSettings) -> list[Experiment]:
    """List every model to fit, for each seed."""
    experiments = []
    for task, split, model in planned_tuning(settings):
        for seed in settings.seeds_for(split):
            experiments.append(Experiment(task, split, model, seed))
    gap = settings.gap_sensitivity
    for split in gap["splits"]:
        experiments.append(Experiment(BINARY, split, gap["model"], settings.run["seeds"][0]))
    return experiments
