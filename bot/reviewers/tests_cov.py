"""TESTS reviewer: source-vs-test movement, deleted/skipped tests. Warnings."""

import re

from bot.explore import ExploredContext
from bot.findings import Finding

_SKIP_MARK = re.compile(r"@pytest\.mark\.(skip|xfail)")
_TEST_DEF = re.compile(r"def (test_\w+)")


def review(ctx: ExploredContext) -> list[Finding]:
    findings: list[Finding] = []

    if ctx.source_changed and not ctx.test_changed:
        first = next(f for f in ctx.files if f.classification == "source")
        anchor = first.added[0][0] if first.added else 1
        findings.append(
            Finding(
                "TESTS",
                "warning",
                first.path,
                anchor,
                f"Source changed with no test change: {', '.join(ctx.source_changed)}",
                "a regression in this change would not be caught by the suite",
            )
        )

    for f in ctx.files:
        if f.classification != "test":
            continue
        for line_no, text in f.added:
            if _SKIP_MARK.search(text):
                findings.append(
                    Finding(
                        "TESTS",
                        "warning",
                        f.path,
                        line_no,
                        "Adds a skip/xfail mark to an existing test",
                        "the behavior this test pinned down is no longer verified",
                    )
                )
        for text in f.removed:
            match = _TEST_DEF.search(text)
            if match:
                findings.append(
                    Finding(
                        "TESTS",
                        "warning",
                        f.path,
                        1,
                        f"Deletes test {match.group(1)}",
                        "the behavior this test pinned down is no longer verified",
                    )
                )
    return findings
