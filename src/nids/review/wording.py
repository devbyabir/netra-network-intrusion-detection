"""Check that living documents no longer use wording the M5 review retired.

Frozen milestone reports and result tables keep their original wording, so they are not searched.
A line may name a retired term in order to retire it, and such lines say so with a marker.
"""

import re
from pathlib import Path

LIVING_DOCUMENTS = [
    "README.md",
    "docs/ROADMAP.md",
    "docs/preprocessing_design.md",
    "docs/scoring_semantics.md",
    "docs/selection_sensitivity.md",
    "docs/m5_v2_result_tables.md",
    "docs/claims_register.md",
    "docs/milestones/M05-review-response.md",
    "docs/m6_protocol.md",
    "docs/m6_icmp_populations.md",
]

RETIRED_TERMS = {
    "final test": r"final[- ]test",
    "blind test": r"blind[- ]test|blind final",
    "robust detection": r"robust(ly)?\s+(attack\s+)?detect",
    "approved model": r"approved\s+(final\s+)?(demonstration\s+)?model",
    "confirmed benign": r"confirmed[- ]benign",
    "confirmed attack": r"confirmed[- ]attack",
}

# Only 130 of these flows are on Friday, so this count must always state its scope.
WHOLE_WEEK_COUNT = "1,129"

# Marks a line that quotes a retired term to record or forbid it.
QUOTED_MARKER = "<!-- wording: quoted -->"

# M3's design text uses "confirmed" for the Attempted split. It is older than the review, and the
# wording check applies to new claims. These two lines are listed so that a new one still fails.
HISTORICAL_LINES = {
    "docs/preprocessing_design.md": [
        "Confirmed attacks not split",
        "The test set is all confirmed flows",
    ],
}


class WordingError(RuntimeError):
    """A living document still uses wording the review retired."""


def line_findings(path: str, text: str) -> list[dict]:
    """Return every line in one document that uses a retired term."""
    findings = []
    allowed = HISTORICAL_LINES.get(path, [])
    for number, line in enumerate(text.splitlines(), start=1):
        if QUOTED_MARKER in line or any(item in line for item in allowed):
            continue
        for term, pattern in RETIRED_TERMS.items():
            if re.search(pattern, line, flags=re.IGNORECASE):
                findings.append({"file": path, "line": number, "term": term, "text": line.strip()})
    return findings


def scope_findings(path: str, text: str) -> list[dict]:
    """Find lines quoting the whole-week lookalike count without saying it covers the week."""
    return [
        {"file": path, "line": number, "term": "1,129 without its scope", "text": line.strip()}
        for number, line in enumerate(text.splitlines(), start=1)
        if WHOLE_WEEK_COUNT in line and "week" not in line.lower()
    ]


def check_wording(root: Path) -> dict:
    """Search every living document. A missing document is a finding, not a silent pass."""
    findings, missing = [], []
    for name in LIVING_DOCUMENTS:
        path = root / name
        if not path.exists():
            missing.append(name)
            continue
        text = path.read_text(encoding="utf-8")
        findings.extend(line_findings(name, text) + scope_findings(name, text))
    return {
        "documents_searched": len(LIVING_DOCUMENTS) - len(missing),
        "missing": missing,
        "findings": findings,
        "passed": not findings and not missing,
    }
