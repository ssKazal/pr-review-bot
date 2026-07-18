"""Auto-fix: only mechanical, behavior-preserving transforms. Never guesses."""

from bot.autofix import autofix_source


def test_fixes_none_comparisons():
    fixed, changes = autofix_source("if x == None:\n    y = a != None\n")
    assert "x is None" in fixed
    assert "a is not None" in fixed
    assert len(changes) == 2


def test_fixes_bare_except():
    fixed, changes = autofix_source("try:\n    f()\nexcept:\n    pass\n")
    assert "except Exception:" in fixed
    assert changes


def test_leaves_clean_code_alone():
    src = "if x is None:\n    pass\nexcept Exception:\n    pass\n"
    fixed, changes = autofix_source(src)
    assert fixed == src
    assert changes == []


def test_does_not_touch_string_literals():
    src = 'msg = "use == None here"\n'
    fixed, _ = autofix_source(src)
    assert fixed == src


def test_idempotent():
    once, _ = autofix_source("if x == None:\n    pass\n")
    twice, changes = autofix_source(once)
    assert twice == once
    assert changes == []
