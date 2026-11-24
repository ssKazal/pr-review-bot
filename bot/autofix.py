"""Auto-fix: mechanical, behavior-preserving transforms only.

Scope is deliberately tiny — fixes that cannot change semantics for sane code
(`is None` → `is None`, bare `except:` → `except Exception:`). Anything that
requires judgment stays a review finding for a human.

CLI:  python -m bot.autofix <file.py> [...]
"""

import io
import re
import sys
import tokenize

TRANSFORMS = [
    (re.compile(r"==\s*None\b"), "is None", "== None → is None"),
    (re.compile(r"!=\s*None\b"), "is not None", "!= None → is not None"),
    (re.compile(r"^(\s*)except\s*:"), r"\1except Exception:", "bare except → except Exception"),
]


def _fix_code_segment(segment: str) -> tuple[str, list[str]]:
    changes = []
    for pattern, replacement, label in TRANSFORMS:
        segment, n = pattern.subn(replacement, segment)
        changes.extend([label] * n)
    return segment, changes


def _protected_spans(text: str) -> dict[int, list[tuple[int, int]]]:
    """Per-line (start_col, end_col) spans of strings and comments.

    Raises tokenize.TokenError / SyntaxError on unparseable input.
    """
    spans: dict[int, list[tuple[int, int]]] = {}
    tokens = tokenize.generate_tokens(io.StringIO(text).readline)
    for tok in tokens:
        if tok.type not in (tokenize.STRING, tokenize.COMMENT):
            continue
        (start_row, start_col), (end_row, end_col) = tok.start, tok.end
        for row in range(start_row, end_row + 1):
            lo = start_col if row == start_row else 0
            hi = end_col if row == end_row else len(tok.line)
            spans.setdefault(row, []).append((lo, hi))
    return spans


def autofix_source(text: str) -> tuple[str, list[str]]:
    """Return (fixed_text, change descriptions).

    Only real code is rewritten: string literals (including docstrings) and
    comments are left byte-for-byte alone, and unparseable source is skipped
    entirely rather than rewritten blind.
    """
    try:
        protected = _protected_spans(text)
    except (tokenize.TokenError, SyntaxError, IndentationError):
        return text, []

    out_lines = []
    changes: list[str] = []
    for line_no, line in enumerate(text.splitlines(keepends=True), start=1):
        pieces: list[str] = []
        cursor = 0
        for lo, hi in sorted(protected.get(line_no, [])):
            lo, hi = max(lo, cursor), max(hi, cursor)
            fixed, found = _fix_code_segment(line[cursor:lo])
            pieces.append(fixed)
            pieces.append(line[lo:hi])  # protected, verbatim
            changes.extend(f"line {line_no}: {label}" for label in found)
            cursor = hi
        fixed, found = _fix_code_segment(line[cursor:])
        pieces.append(fixed)
        changes.extend(f"line {line_no}: {label}" for label in found)
        out_lines.append("".join(pieces))
    return "".join(out_lines), changes


def main() -> int:
    total = 0
    for path in sys.argv[1:]:
        if not path.endswith(".py"):
            continue
        with open(path) as fh:
            original = fh.read()
        fixed, changes = autofix_source(original)
        if changes:
            with open(path, "w") as fh:
                fh.write(fixed)
            for change in changes:
                print(f"{path}: {change}")
            total += len(changes)
    print(f"applied {total} fix(es)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
