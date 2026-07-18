"""Reporter: dedupe, rank by severity, enforce budget, verdict header."""

from bot.findings import Finding
from bot.report import render


def mk(sev, line=1, summary="an issue", cat="LOGIC"):
    return Finding(
        category=cat,
        severity=sev,
        file="app/x.py",
        line=line,
        summary=summary,
        failure_scenario="given X, produces Y",
    )


def test_blockers_rank_first():
    md = render([mk("nit", summary="the nit"), mk("blocker", summary="the blocker")], budget=10)
    assert md.index("the blocker") < md.index("the nit")


def test_verdicts():
    assert "❌" in render([mk("blocker")], budget=10)
    assert "💬" in render([mk("warning")], budget=10)
    assert "✅" in render([], budget=10)


def test_budget_enforced_with_overflow_count():
    findings = [mk("warning", line=i, summary=f"issue {i}") for i in range(15)]
    md = render(findings, budget=10)
    assert md.count("issue ") == 10
    assert "5 more" in md


def test_duplicates_collapse():
    md = render([mk("blocker", line=3), mk("blocker", line=4)], budget=10)
    assert md.count("an issue") == 1
