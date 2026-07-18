"""Reporter: dedupe, rank, enforce the finding budget, render the PR comment."""

from bot.findings import SEVERITY_ORDER, Finding

_VERDICT_HEADERS = {
    "blocker": "❌ **Changes requested** — blocking issues found.",
    "comment": "💬 **Comments** — non-blocking issues worth a look.",
    "clean": "✅ **No issues found** by the automated review.",
}


def verdict_of(findings: list[Finding]) -> str:
    if any(f.severity == "blocker" for f in findings):
        return "blocker"
    return "comment" if findings else "clean"


def dedupe(findings: list[Finding]) -> list[Finding]:
    seen: set[tuple[str, str, str]] = set()
    result = []
    for f in findings:
        key = (f.category, f.file, f.summary)
        if key not in seen:
            seen.add(key)
            result.append(f)
    return result


def render(findings: list[Finding], budget: int) -> str:
    unique = sorted(
        dedupe(findings), key=lambda f: (SEVERITY_ORDER[f.severity], f.file, f.line)
    )
    lines = ["### 🤖 PR Review Bot", "", _VERDICT_HEADERS[verdict_of(unique)], ""]
    for f in unique[:budget]:
        lines.append(
            f"- **[{f.category}/{f.severity}]** `{f.file}:{f.line}` — {f.summary}."
            f" _Failure scenario:_ {f.failure_scenario}."
        )
    overflow = len(unique) - budget
    if overflow > 0:
        lines.append(f"- …and {overflow} more findings not shown (budget: {budget}).")
    lines += ["", "<sub>Categories per docs/REVIEW_LOGIC.md · findings anchor to changed lines only</sub>"]
    return "\n".join(lines)
