"""Auto-fix: mechanical, behavior-preserving transforms only.

Scope is deliberately tiny — fixes that cannot change semantics for sane code
(`is None` → `is None`, bare `except:` → `except Exception:`). Anything that
requires judgment stays a review finding for a human.

CLI:  python -m bot.autofix <file.py> [...]
"""

import re
import sys

_STRING = re.compile(r"(\"(?:[^\"\\]|\\.)*\"|'(?:[^'\\]|\\.)*')")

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


def autofix_source(text: str) -> tuple[str, list[str]]:
    """Return (fixed_text, change descriptions). String literals are untouched."""
    out_lines = []
    changes: list[str] = []
    for line_no, line in enumerate(text.splitlines(keepends=True), start=1):
        parts = _STRING.split(line)
        for i, part in enumerate(parts):
            if i % 2 == 1:  # a string literal segment
                continue
            fixed, found = _fix_code_segment(part)
            parts[i] = fixed
            changes.extend(f"line {line_no}: {label}" for label in found)
        out_lines.append("".join(parts))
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
