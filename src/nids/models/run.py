"""Run Milestone 4 stages.

Run with: python -m nids.models.run --stage fit
Stages, in order: fit, evaluate, portscan, evidence, report.

Every stage can be re-run after an interruption, and it skips work that is already saved.
"""

import argparse
import json
import sys
import time

from nids.config import ConfigError, load_config
from nids.data.loading import SchemaError
from nids.data.policy import load_policy
from nids.data.schema import FEATURE_SCHEMA_VERSION
from nids.models.data import SplitMismatchError, load_experiment_data
from nids.models.pipeline import (
    SelectionIntegrityError,
    default_paths,
    run_evaluate_stage,
    run_fit_stage,
)
from nids.models.settings import load_settings
from nids.review.manifest import EvidenceProtectedError, refuse_after_protection

RUN_NAME = "m4"


def resource_summary(started: float) -> dict:
    """Return elapsed time, CPU time and, on Windows, peak memory for this process."""
    usage = {
        "elapsed_seconds": round(time.perf_counter() - started, 1),
        "cpu_seconds": round(time.process_time(), 1),
    }
    if sys.platform == "win32":
        import ctypes
        from ctypes import wintypes

        class MemoryCounters(ctypes.Structure):
            _fields_ = [
                ("cb", wintypes.DWORD),
                ("PageFaultCount", wintypes.DWORD),
                ("PeakWorkingSetSize", ctypes.c_size_t),
                ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t),
                ("PeakPagefileUsage", ctypes.c_size_t),
            ]

        counters = MemoryCounters()
        counters.cb = ctypes.sizeof(counters)
        psapi = ctypes.WinDLL("psapi")
        psapi.GetProcessMemoryInfo.argtypes = [
            wintypes.HANDLE,
            ctypes.POINTER(MemoryCounters),
            wintypes.DWORD,
        ]
        ctypes.windll.kernel32.GetCurrentProcess.restype = wintypes.HANDLE
        process = ctypes.windll.kernel32.GetCurrentProcess()
        if psapi.GetProcessMemoryInfo(process, ctypes.byref(counters), counters.cb):
            usage["peak_memory_gib"] = round(counters.PeakWorkingSetSize / 1024**3, 2)
    return usage


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--stage", choices=["fit", "evaluate", "portscan", "evidence", "report"], required=True
    )
    arguments = parser.parse_args()

    started = time.perf_counter()
    config = load_config()
    try:
        refuse_after_protection(config.paths.results, "The M4 run")
    except EvidenceProtectedError as error:
        print(f"[FAIL] {error}")
        return 1
    paths = default_paths(config, RUN_NAME)
    try:
        policy = load_policy()
        settings = load_settings()
        if arguments.stage == "report":
            from nids.evaluation.report import write_report

            write_report(paths, settings, config)
            print("Stage report complete.")
            return 0
        data = load_experiment_data(config, policy, settings)
        if arguments.stage == "fit":
            run_fit_stage(data, settings, paths, config, policy.raw, FEATURE_SCHEMA_VERSION)
        elif arguments.stage == "evaluate":
            run_evaluate_stage(data, settings, paths)
        elif arguments.stage == "evidence":
            from nids.evaluation.evidence import run_evidence

            run_evidence(data, settings, paths)
        else:
            from nids.evaluation.portscan import run_portscan_analysis

            run_portscan_analysis(data, settings, paths)
    except (
        ConfigError,
        SchemaError,
        SplitMismatchError,
        SelectionIntegrityError,
        OSError,
    ) as error:
        print(f"[FAIL] {error}")
        return 1
    usage = resource_summary(started)
    (paths.root / f"resources_{arguments.stage}.json").write_text(json.dumps(usage, indent=2))
    print(f"Stage {arguments.stage} complete: {usage}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
