"""Turn the experiment configuration into a list of jobs."""

from dataclasses import dataclass

from nids.models.settings import ModelSettings

LEAVE_OUT_PATTERN = "leave_out_*"


@dataclass(frozen=True)
class Job:
    """One fitted model, named so that every saved file can be traced back to it."""

    experiment: str
    scenario: str
    task: str
    split: str
    model: str
    feature_set: str
    seed: int

    @property
    def key(self) -> str:
        return (
            f"{self.experiment}__{self.scenario}__{self.task}__{self.split}__"
            f"{self.model}__{self.feature_set}__seed{self.seed}"
        )


def seeds_for(settings: ModelSettings, block: dict, split: str, model: str) -> list[int]:
    """Choose seeds. Models that ignore the seed need only one run."""
    run = settings.run
    if "seeds" in block:
        return block["seeds"]
    if split in run["reference_splits"]:
        return run["reference_seeds"]
    if model in run["deterministic_models"]:
        return run["seeds"][:1]
    return run["seeds"]


def expand_splits(block: dict, split_names: list[str]) -> list[str]:
    splits = []
    for name in block["splits"]:
        if name == LEAVE_OUT_PATTERN:
            splits += sorted(split for split in split_names if split.startswith("leave_out_"))
        else:
            splits.append(name)
    return splits


def expand_jobs(settings: ModelSettings, split_names: list[str]) -> list[Job]:
    """List every job, grouped by scenario so each scenario's data is built only once."""
    jobs = []
    for block in settings.raw["experiments"]:
        for scenario in block["scenarios"]:
            for split in expand_splits(block, split_names):
                for model in block["models"]:
                    for feature_set in block["feature_sets"]:
                        for seed in seeds_for(settings, block, split, model):
                            jobs.append(
                                Job(
                                    block["name"],
                                    scenario,
                                    block["task"],
                                    split,
                                    model,
                                    feature_set,
                                    seed,
                                )
                            )
    return sorted(jobs, key=lambda job: job.scenario != "primary")


def selection_group(split: str, settings: ModelSettings) -> str:
    """Name the selection that supplies a split's parameters."""
    if split in settings.raw["selection"]["friday"]["applies_to"]:
        return "friday"
    if split == "random":
        return "random"
    return "time_blocked_gap120"


def calibration_method(split: str, settings: ModelSettings) -> str:
    """State how a split's thresholds were set, so every result can report it."""
    methods = settings.raw["calibration"]
    if split in methods:
        return methods[split]
    if split.startswith("leave_out_"):
        return methods["leave_out"]
    if split.startswith("time_blocked"):
        return methods["time_blocked"]
    raise KeyError(f"No calibration method for split {split!r}")
