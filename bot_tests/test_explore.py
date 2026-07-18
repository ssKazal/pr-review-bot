"""Explore stage: parse the diff into a compact factual context, no judgments."""

from bot.explore import classify_path, explore


def test_classify_path():
    assert classify_path("app/cart.py") == "source"
    assert classify_path("bot/explore.py") == "source"
    assert classify_path("tests/test_cart.py") == "test"
    assert classify_path("bot_tests/test_explore.py") == "test"
    assert classify_path("README.md") == "docs"
    assert classify_path("docs/ARCHITECTURE.md") == "docs"
    assert classify_path(".github/workflows/ci.yml") == "ci"
    assert classify_path("pyproject.toml") == "config"


def test_explore_bad_logic(load_diff):
    ctx = explore(load_diff("bad_logic.diff"))
    assert [f.path for f in ctx.files] == ["app/pricing.py"]
    assert ctx.source_changed == ["app/pricing.py"]
    assert ctx.test_changed == []
    assert ctx.tests_moved_with_source is False


def test_explore_tracks_added_line_numbers(load_diff):
    ctx = explore(load_diff("security_issue.diff"))
    added = dict(ctx.files[0].added)
    # line numbers must map into the new file so findings anchor correctly
    assert added[3] == 'password = "hunter2"'
    assert added[7] == "    return eval(user_expr)"


def test_explore_risk_flags(load_diff):
    ctx = explore(load_diff("security_issue.diff"))
    assert "eval-exec" in ctx.risk_flags
    assert "subprocess" in ctx.risk_flags
    assert "secrets" in ctx.risk_flags


def test_explore_clean_pr_has_test_movement(load_diff):
    ctx = explore(load_diff("clean_with_tests.diff"))
    assert ctx.tests_moved_with_source is True
    assert ctx.risk_flags == []


def test_explore_summary_is_bounded(load_diff):
    # the whole point of Explore: whatever the diff, the summary stays small
    summary = explore(load_diff("security_issue.diff")).summary()
    assert len(summary.splitlines()) <= 40
    assert "app/tools.py" in summary
