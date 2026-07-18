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


def test_does_not_touch_docstrings():
    # regression: the bot rewrote prose inside its own module docstring
    src = '"""Rewrites == None into is None.\n\nMore prose about != None here.\n"""\nx = 1\n'
    fixed, changes = autofix_source(src)
    assert fixed == src
    assert changes == []


def test_does_not_touch_comments():
    src = "x = 1  # compare with == None is wrong\n"
    fixed, changes = autofix_source(src)
    assert fixed == src
    assert changes == []


def test_still_fixes_code_on_a_line_that_also_has_a_comment():
    fixed, changes = autofix_source("if x == None:  # legacy == None style\n    pass\n")
    assert "if x is None:" in fixed
    assert "# legacy == None style" in fixed
    assert len(changes) == 1


def test_unparseable_source_is_left_alone():
    src = "def broken(:\n  == None\n"
    fixed, changes = autofix_source(src)
    assert fixed == src
    assert changes == []


def test_idempotent():
    once, _ = autofix_source("if x == None:\n    pass\n")
    twice, changes = autofix_source(once)
    assert twice == once
    assert changes == []
