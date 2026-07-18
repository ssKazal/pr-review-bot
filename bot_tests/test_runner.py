"""End to end: diff in, markdown review out. This is the bot's public contract."""

from bot.runner import run_review


def test_flags_known_bug_in_sample_pr(load_diff):
    result = run_review(load_diff("bad_logic.diff"))
    assert result.verdict == "blocker"
    assert "mutable default" in result.markdown.lower()
    assert "app/pricing.py" in result.markdown


def test_security_pr_is_blocked_end_to_end(load_diff):
    result = run_review(load_diff("security_issue.diff"))
    assert result.verdict == "blocker"
    assert "eval" in result.markdown.lower()


def test_clean_pr_passes(load_diff):
    result = run_review(load_diff("clean_with_tests.diff"))
    assert result.verdict == "clean"
    assert "✅" in result.markdown


def test_docs_only_pr_passes_without_code_review(load_diff):
    result = run_review(load_diff("docs_only.diff"))
    assert result.verdict == "clean"


def test_reviewers_run_in_parallel(load_diff):
    # the runner must fan reviewers out concurrently (step 9 requirement)
    result = run_review(load_diff("security_issue.diff"))
    assert result.parallel is True
    assert result.reviewers_run >= 3
