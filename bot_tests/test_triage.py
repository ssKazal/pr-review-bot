"""Issue triage: deterministic labeling + priority from title/body keywords."""

from bot.triage import triage


def test_bug_report():
    result = triage("App crashes on checkout", "Steps: add item, error appears")
    assert "bug" in result["labels"]
    assert result["priority"] == "high"  # crash escalates


def test_security_issue_is_high_priority():
    result = triage("Possible security problem", "token leaks in logs")
    assert "security" in result["labels"]
    assert result["priority"] == "high"


def test_feature_request():
    result = triage("Feature request: export to CSV", "please add support for exports")
    assert "enhancement" in result["labels"]
    assert result["priority"] == "normal"


def test_question():
    result = triage("How do I run the tests?", "just wondering")
    assert "question" in result["labels"]


def test_unclassifiable_gets_needs_triage():
    result = triage("hello", "")
    assert result["labels"] == ["needs-triage"]


def test_comment_marks_action_as_automatic():
    result = triage("App crashes", "error")
    assert "automatic" in result["comment"].lower()
