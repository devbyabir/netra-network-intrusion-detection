"""Load and validate project configuration from a TOML file.

Validation happens once, here, so a mistake in a config file stops the run with a
clear message instead of causing a confusing failure hours into an experiment.
"""

import re
import tomllib
from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG_PATH = PROJECT_ROOT / "configs" / "default.toml"

REQUIRED_PATH_KEYS = ("data_raw", "data_interim", "data_processed", "models", "results")
SHA256_PATTERN = re.compile(r"[0-9a-f]{64}")
CRC32_PATTERN = re.compile(r"[0-9a-f]{8}")


class ConfigError(ValueError):
    """Raised when a configuration file is missing or invalid."""


@dataclass(frozen=True)
class Paths:
    """Absolute project directories, resolved from the relative config values."""

    data_raw: Path
    data_interim: Path
    data_processed: Path
    models: Path
    results: Path


@dataclass(frozen=True)
class DatasetConfig:
    """Where the dataset comes from and how to confirm a copy is the right one."""

    name: str
    version: str
    url: str
    archive_name: str
    size_bytes: int
    sha256: str  # Empty only before the first download has been pinned.
    extract_dir: str
    members: dict[str, str]  # File name -> expected CRC-32 as lowercase hex.


@dataclass(frozen=True)
class Config:
    """Validated settings. Frozen so a run cannot change them part-way through."""

    seed: int
    paths: Paths
    min_free_disk_gb: float
    dataset: DatasetConfig
    source_path: Path


def _require_section(raw: dict, name: str) -> dict:
    section = raw.get(name)
    if not isinstance(section, dict):
        raise ConfigError(f"Missing section [{name}] in the configuration file.")
    return section


def _parse_seed(project: dict) -> int:
    seed = project.get("seed")
    # bool is a subclass of int in Python, so `seed = true` must be rejected explicitly.
    if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
        raise ConfigError(f"project.seed must be a non-negative integer, got {seed!r}.")
    return seed


def _parse_min_free_disk(environment: dict) -> float:
    value = environment.get("min_free_disk_gb")
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
        raise ConfigError(
            f"environment.min_free_disk_gb must be a non-negative number, got {value!r}."
        )
    return float(value)


def _resolve_project_path(key: str, value: object, root: Path) -> Path:
    """Return an absolute path, refusing anything outside the project root.

    Keeping every path inside the project means a config typo cannot make the
    pipeline write to, or delete from, an unrelated folder.
    """
    if not isinstance(value, str) or not value.strip():
        raise ConfigError(f"paths.{key} must be a non-empty string, got {value!r}.")
    if Path(value).is_absolute():
        raise ConfigError(f"paths.{key} must be relative to the project root, got {value!r}.")

    resolved = (root / value).resolve()
    if not resolved.is_relative_to(root.resolve()):
        raise ConfigError(f"paths.{key} points outside the project root: {value!r}.")
    return resolved


def _parse_paths(section: dict, root: Path) -> Paths:
    missing = [key for key in REQUIRED_PATH_KEYS if key not in section]
    if missing:
        raise ConfigError(f"Missing keys in [paths]: {', '.join(missing)}.")
    resolved = {key: _resolve_project_path(key, section[key], root) for key in REQUIRED_PATH_KEYS}
    return Paths(**resolved)


def _require_text(section: dict, key: str) -> str:
    value = section.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ConfigError(f"dataset.{key} must be a non-empty string, got {value!r}.")
    return value


def _parse_dataset(section: dict) -> DatasetConfig:
    url = _require_text(section, "url")
    if not url.startswith("https://"):
        raise ConfigError(f"dataset.url must use https, got {url!r}.")

    size_bytes = section.get("size_bytes")
    if isinstance(size_bytes, bool) or not isinstance(size_bytes, int) or size_bytes <= 0:
        raise ConfigError(f"dataset.size_bytes must be a positive integer, got {size_bytes!r}.")

    sha256 = section.get("sha256", "")
    if not isinstance(sha256, str) or (sha256 and not SHA256_PATTERN.fullmatch(sha256)):
        raise ConfigError(f"dataset.sha256 must be empty or 64 lowercase hex, got {sha256!r}.")

    members = section.get("members")
    if not isinstance(members, dict) or not members:
        raise ConfigError("dataset.members must list at least one file.")
    for name, crc in members.items():
        if not isinstance(crc, str) or not CRC32_PATTERN.fullmatch(crc):
            raise ConfigError(f"dataset.members CRC-32 for {name!r} is invalid: {crc!r}.")

    return DatasetConfig(
        name=_require_text(section, "name"),
        version=_require_text(section, "version"),
        url=url,
        archive_name=_require_text(section, "archive_name"),
        size_bytes=size_bytes,
        sha256=sha256,
        extract_dir=_require_text(section, "extract_dir"),
        members=dict(members),
    )


def load_config(path: Path = DEFAULT_CONFIG_PATH, root: Path = PROJECT_ROOT) -> Config:
    """Read a TOML file and return validated settings.

    Raises ConfigError if the file is missing, malformed or incomplete.
    """
    path = Path(path)
    try:
        with path.open("rb") as file:
            raw = tomllib.load(file)
    except FileNotFoundError as error:
        raise ConfigError(f"Configuration file not found: {path}") from error
    except tomllib.TOMLDecodeError as error:
        raise ConfigError(f"Configuration file is not valid TOML: {path}: {error}") from error

    return Config(
        seed=_parse_seed(_require_section(raw, "project")),
        paths=_parse_paths(_require_section(raw, "paths"), root),
        min_free_disk_gb=_parse_min_free_disk(_require_section(raw, "environment")),
        dataset=_parse_dataset(_require_section(raw, "dataset")),
        source_path=path.resolve(),
    )
