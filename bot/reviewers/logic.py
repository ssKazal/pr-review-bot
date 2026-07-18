"""LOGIC reviewer: correctness patterns on changed source lines. Blockers only."""

import re

from bot.explore import ExploredContext
from bot.findings import Finding

# (pattern, summary, failure scenario) — one finding per rule per file (dedupe)
RULES = [
    (
        re.compile(r"def \w+\([^)]*=\s*(\[\]|\{\}|\(\))"),
        "Mutable default argument",
        "the default object is created once and shared across calls, so state from one call leaks into the next",
    ),
    (
        re.compile(r"^\s*except\s*:"),
        "Bare except swallows all exceptions",
        "a KeyboardInterrupt or a genuine bug is silently caught and turned into the fallback value",
    ),
    (
        re.compile(r"[=!]=\s*None\b"),
        "Comparison with == None instead of is None",
        "an object overriding __eq__ can compare equal to None and take the wrong branch",
    ),
    (
        re.compile(r"range\(len\(\w+\)\s*-\s*1\)"),
        "range(len(x) - 1) skips the last element",
        "given a list of n items, the loop visits only the first n-1, so the last item is never processed",
    ),
]


def review(ctx: ExploredContext) -> list[Finding]:
    findings: list[Finding] = []
    for f in ctx.files:
        if f.classification != "source":
            continue
        seen: set[str] = set()
        for line_no, text in f.added:
            for pattern, summary, scenario in RULES:
                if summary not in seen and pattern.search(text):
                    seen.add(summary)
                    findings.append(
                        Finding("LOGIC", "blocker", f.path, line_no, summary, scenario)
                    )
    return findings
