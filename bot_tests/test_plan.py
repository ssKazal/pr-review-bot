"""Plan stage: decide which reviewers run and the finding budget."""

from bot.explore import explore
from bot.plan import plan


def test_docs_only_pr_skips_code_reviewers(load_diff):
    p = plan(explore(load_diff("docs_only.diff")))
    assert "logic" not in p.reviewers
    assert "security" not in p.reviewers
    assert "tests" not in p.reviewers


def test_source_pr_runs_logic_and_tests(load_diff):
    p = plan(explore(load_diff("bad_logic.diff")))
    assert "logic" in p.reviewers
    assert "tests" in p.reviewers


def test_security_runs_when_risk_flags_present(load_diff):
    assert "security" in plan(explore(load_diff("security_issue.diff"))).reviewers
    assert "security" not in plan(explore(load_diff("clean_with_tests.diff"))).reviewers


def test_budget_shrinks_for_small_prs(load_diff):
    assert plan(explore(load_diff("docs_only.diff"))).budget == 5
    assert plan(explore(load_diff("bad_logic.diff"))).budget == 5
    # budget is 10 once a PR crosses 30 changed lines (exercised in runner test)
