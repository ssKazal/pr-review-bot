"""Each reviewer must flag its known bugs in the fixture PRs — and nothing else."""

from bot.explore import explore
from bot.reviewers import logic, security, style, tests_cov


def summaries(findings):
    return " | ".join(f.summary.lower() for f in findings)


# --- logic reviewer -----------------------------------------------------------


def test_logic_flags_known_bugs(load_diff):
    findings = logic.review(explore(load_diff("bad_logic.diff")))
    text = summaries(findings)
    assert "mutable default" in text
    assert "bare except" in text
    assert "== none" in text or "is none" in text
    assert "range(len" in text  # off-by-one: last element never summed
    assert all(f.category == "LOGIC" and f.severity == "blocker" for f in findings)


def test_logic_findings_anchor_to_changed_lines(load_diff):
    for f in logic.review(explore(load_diff("bad_logic.diff"))):
        assert f.file == "app/pricing.py"
        assert f.line > 0
        assert f.failure_scenario  # concrete-or-silent rule


def test_logic_silent_on_clean_pr(load_diff):
    assert logic.review(explore(load_diff("clean_with_tests.diff"))) == []


# --- security reviewer --------------------------------------------------------


def test_security_flags_known_issues(load_diff):
    findings = security.review(explore(load_diff("security_issue.diff")))
    text = summaries(findings)
    assert "eval" in text
    assert "shell=true" in text
    assert "hardcoded" in text
    assert all(f.severity == "blocker" for f in findings)


def test_security_silent_on_clean_pr(load_diff):
    assert security.review(explore(load_diff("clean_with_tests.diff"))) == []


# --- test-coverage reviewer ---------------------------------------------------


def test_tests_flags_source_without_tests(load_diff):
    findings = tests_cov.review(explore(load_diff("bad_logic.diff")))
    assert any("no test change" in f.summary.lower() for f in findings)
    assert all(f.severity == "warning" for f in findings)


def test_tests_flags_skips_and_deletions(load_diff):
    text = summaries(tests_cov.review(explore(load_diff("skipped_test.diff"))))
    assert "skip" in text
    assert "test_remove_missing_raises" in text  # names the deleted test


def test_tests_silent_when_coverage_moves_with_code(load_diff):
    assert tests_cov.review(explore(load_diff("clean_with_tests.diff"))) == []


# --- style reviewer -----------------------------------------------------------


def test_style_is_nit_only_and_capped(load_diff):
    findings = style.review(explore(load_diff("bad_logic.diff")))
    assert len(findings) <= 3
    assert all(f.severity == "nit" for f in findings)
