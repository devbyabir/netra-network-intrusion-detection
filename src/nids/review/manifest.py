"""Protect finished evidence with a hash manifest.

The M5 package hashes what could change a result, such as models and thresholds. It does not hash
the results themselves. This manifest covers those too, so any later change can be detected.
"""

import json
from datetime import UTC, datetime
from pathlib import Path

from nids.reproducibility import file_sha256

MANIFEST_NAME = "evidence_manifest.json"
PROTECTED_FOLDERS = (
    "results/audit",
    "results/label_review",
    "results/splits",
    "results/m4",
    "results/m5",
    "models/m4",
    "models/m5",
)
PROTECTED_FILES = (
    "data/raw/CICIDS2017_improved.zip",
    "data/processed/split_assignments.parquet",
    "docs/dataset_audit_tables.md",
    "docs/split_tables.md",
    "docs/m4_result_tables.md",
    "docs/m5_result_tables.md",
    "docs/milestones/M01-foundation.md",
    "docs/milestones/M02-dataset-audit.md",
    "docs/milestones/M03-preprocessing-splits.md",
    "docs/milestones/M04-baselines.md",
    "docs/milestones/M05-corrections-sensitivity.md",
    "configs/default.toml",
    "configs/experiment.toml",
    "configs/models.toml",
    "configs/m5.toml",
)


class EvidenceProtectedError(RuntimeError):
    """Raised when something would change, or has changed, protected evidence."""


def manifest_path(results: Path) -> Path:
    return results / "review" / MANIFEST_NAME


def refuse_after_protection(results: Path, action: str) -> None:
    """Stop a stage that writes into protected folders, once the evidence is protected."""
    if manifest_path(results).exists():
        raise EvidenceProtectedError(
            f"{action} would write to protected evidence. Use a new output folder instead."
        )


def protected_paths(root: Path, folders: tuple, files: tuple) -> list[Path]:
    """List every protected file. A named file that is missing is an error, not a gap."""
    paths = []
    for folder in folders:
        paths.extend(path for path in (root / folder).rglob("*") if path.is_file())
    for name in files:
        path = root / name
        if not path.is_file():
            raise EvidenceProtectedError(f"Protected file is missing: {name}")
        paths.append(path)
    return sorted(set(paths))


def hash_files(root: Path, folders: tuple, files: tuple) -> dict[str, str]:
    paths = protected_paths(root, folders, files)
    return {path.relative_to(root).as_posix(): file_sha256(path) for path in paths}


def create_manifest(
    root: Path, results: Path, folders: tuple = PROTECTED_FOLDERS, files: tuple = PROTECTED_FILES
) -> dict:
    """Record the evidence once. A second call is refused, so a baseline cannot be replaced."""
    path = manifest_path(results)
    if path.exists():
        raise EvidenceProtectedError("The evidence manifest already exists.")
    manifest = {
        "created_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "folders": list(folders),
        "named_files": list(files),
        "files": hash_files(root, folders, files),
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def verify_manifest(root: Path, results: Path) -> dict:
    """Fail if any protected file changed, disappeared or was added."""
    path = manifest_path(results)
    if not path.exists():
        raise EvidenceProtectedError("No evidence manifest exists yet.")
    saved = json.loads(path.read_text(encoding="utf-8"))
    current = hash_files(root, tuple(saved["folders"]), tuple(saved["named_files"]))
    expected = saved["files"]
    problems = {
        "changed": sorted(k for k in expected.keys() & current.keys() if expected[k] != current[k]),
        "missing": sorted(expected.keys() - current.keys()),
        "added": sorted(current.keys() - expected.keys()),
    }
    if any(problems.values()):
        raise EvidenceProtectedError(f"Protected evidence differs: {problems}")
    return {"files_verified": len(current), "manifest_sha256": file_sha256(path)}
