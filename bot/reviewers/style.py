"""STYLE reviewer: deliberately tiny nit-only rule set, capped at 3 findings."""

import re

from bot.explore import ExploredContext
from bot.findings import Finding

MAX_FINDINGS = 3

RULES = [
    (
        re.compile(r"^\s*print\("),
        "print() left in library code",
        "debug output leaks to stdout in production",
    ),
    (
        re.compile(r"#\s*(TODO|FIXME)\b(?!.*#\d)"),
        "TODO/FIXME without an issue reference",
        "the intent is lost once the author moves on; nothing tracks it",
    ),
]


def review(ctx: ExploredContext) -> list[Finding]:
    findings: list[Finding] = []
    for f in ctx.files:
        if f.classification != "source":
            continue
        for line_no, text in f.added:
            for pattern, summary, scenario in RULES:
                if pattern.search(text):
                    findings.append(Finding("STYLE", "nit", f.path, line_no, summary, scenario))
                    if len(findings) >= MAX_FINDINGS:
                        return findings
    return findings
