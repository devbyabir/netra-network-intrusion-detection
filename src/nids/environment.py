"""Self-check that this machine can run the project.

Run with: python -m nids.environment

Exits with status 0 if every check passes and 1 otherwise, so the check can also
be used by scripts.
"""

import importlib
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path

from nids.config import PROJECT_ROOT, Config, ConfigError, load_config

MINIMUM_PYTHON = (3, 11)
REQUIRED_IMPORTS = ("numpy", "pandas", "sklearn", "pyarrow")
BYTES_PER_GB = 1024**3
SMOKE_TEST_MIN_ACCURACY = 0.7


@dataclass(frozen=True)
class CheckResult:
    name: str
    passed: bool
    detail: str


def check_python(version: tuple[int, int] | None = None) -> CheckResult:
    version = version or sys.version_info[:2]
    return CheckResult(
        "python",
        version >= MINIMUM_PYTHON,
        f"found {version[0]}.{version[1]}, need {MINIMUM_PYTHON[0]}.{MINIMUM_PYTHON[1]}+",
    )


def check_import(module_name: str) -> CheckResult:
    try:
        module = importlib.import_module(module_name)
    except ImportError as error:
        return CheckResult(f"import {module_name}", False, str(error))
    return CheckResult(
        f"import {module_name}", True, f"version {getattr(module, '__version__', 'unknown')}"
    )


def check_disk_space(path: Path, minimum_gb: float) -> CheckResult:
    free_gb = shutil.disk_usage(path).free / BYTES_PER_GB
    return CheckResult(
        "disk space", free_gb >= minimum_gb, f"{free_gb:.1f} GB free, need {minimum_gb:.1f} GB"
    )


def check_ml_smoke_test(seed: int) -> CheckResult:
    """Fit a tiny pipeline on synthetic data.

    A successful import does not prove that compiled libraries work on this Python
    version, so this runs real code. It says nothing about intrusion detection.
    """
    try:
        from sklearn.datasets import make_classification
        from sklearn.linear_model import LogisticRegression
        from sklearn.model_selection import train_test_split
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler
    except ImportError as error:
        return CheckResult("ml smoke test", False, str(error))

    features, labels = make_classification(n_samples=400, n_features=10, random_state=seed)
    x_train, x_test, y_train, y_test = train_test_split(
        features, labels, test_size=0.25, random_state=seed
    )
    pipeline = make_pipeline(StandardScaler(), LogisticRegression(random_state=seed))
    accuracy = pipeline.fit(x_train, y_train).score(x_test, y_test)
    return CheckResult(
        "ml smoke test",
        accuracy >= SMOKE_TEST_MIN_ACCURACY,
        f"synthetic accuracy {accuracy:.3f}, need {SMOKE_TEST_MIN_ACCURACY}",
    )


def run_checks(config: Config) -> list[CheckResult]:
    results = [check_python()]
    results += [check_import(name) for name in REQUIRED_IMPORTS]
    results.append(check_disk_space(PROJECT_ROOT, config.min_free_disk_gb))
    results.append(check_ml_smoke_test(config.seed))
    return results


def main() -> int:
    try:
        config = load_config()
    except ConfigError as error:
        print(f"[FAIL] configuration: {error}")
        return 1

    results = run_checks(config)
    for result in results:
        print(f"[{'PASS' if result.passed else 'FAIL'}] {result.name}: {result.detail}")

    passed = sum(result.passed for result in results)
    print(f"{passed}/{len(results)} checks passed")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
