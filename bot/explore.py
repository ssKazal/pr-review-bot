"""Explore stage: turn a unified diff into a compact, factual review context.

This is the only stage that touches raw diff bytes. Everything downstream
works from the ExploredContext it produces.
"""

import re
from dataclasses import dataclass, field

_RISK_PATTERNS = {
    "eval-exec": re.compile(r"\b(eval|exec)\("),
    "subprocess": re.compile(r"\bsubprocess\b|shell\s*=\s*True"),
    "secrets": re.compile(r"(?i)\b(password|passwd|secret|token|api_key)\b"),
    "serialization": re.compile(r"\bpickle\.loads?\(|\byaml\.load\("),
    "sql": re.compile(r"(?i)\b(select|insert|update|delete)\b.*\b(from|into|set|where)\b"),
    "weak-hash": re.compile(r"hashlib\.(md5|sha1)\("),
}


def classify_path(path: str) -> str:
    name = path.rsplit("/", 1)[-1]
    if path.startswith(".github/"):
        return "ci"
    if "test" in path.split("/")[0] or name.startswith("test_"):
        return "test"
    if name.endswith((".md", ".rst", ".txt")):
        return "docs"
    if name.endswith((".toml", ".cfg", ".ini", ".yml", ".yaml", ".json")) or name.startswith("."):
        return "config"
    return "source"


@dataclass
class FileDiff:
    path: str
    classification: str
    added: list[tuple[int, str]] = field(default_factory=list)  # (new-file line, text)
    removed: list[str] = field(default_factory=list)


@dataclass
class ExploredContext:
    files: list[FileDiff]

    @property
    def source_changed(self) -> list[str]:
        return [f.path for f in self.files if f.classification == "source"]

    @property
    def test_changed(self) -> list[str]:
        return [f.path for f in self.files if f.classification == "test"]

    @property
    def tests_moved_with_source(self) -> bool:
        return bool(self.source_changed) and bool(self.test_changed)

    @property
    def changed_line_count(self) -> int:
        return sum(len(f.added) + len(f.removed) for f in self.files)

    @property
    def risk_flags(self) -> list[str]:
        flags = []
        for name, pattern in _RISK_PATTERNS.items():
            for f in self.files:
                if f.classification in ("source", "config", "ci") and any(
                    pattern.search(text) for _, text in f.added
                ):
                    flags.append(name)
                    break
        return flags

    def summary(self) -> str:
        """The bounded factual summary that crosses back to the orchestrator."""
        lines = [
            f"PR touches {len(self.files)} file(s), {self.changed_line_count} changed line(s).",
            "Files:",
        ]
        for f in self.files[:20]:
            lines.append(f"  - {f.path} [{f.classification}] +{len(f.added)}/-{len(f.removed)}")
        if len(self.files) > 20:
            lines.append(f"  … and {len(self.files) - 20} more files")
        moved = "yes" if self.tests_moved_with_source else "no"
        lines.append(f"Tests moved with source: {moved}")
        lines.append(f"Risk flags: {', '.join(self.risk_flags) or 'none'}")
        return "\n".join(lines[:40])


def explore(diff_text: str) -> ExploredContext:
    files: list[FileDiff] = []
    current: FileDiff | None = None
    new_line = 0
    for raw in diff_text.splitlines():
        if raw.startswith("diff --git "):
            b_path = raw.split(" b/", 1)[1].strip()
            current = FileDiff(path=b_path, classification=classify_path(b_path))
            files.append(current)
        elif raw.startswith(("index ", "--- ", "+++ ", "new file", "deleted file", "similarity", "rename ", "old mode", "new mode")):
            continue
        elif raw.startswith("@@"):
            match = re.search(r"\+(\d+)", raw)
            new_line = int(match.group(1)) if match else 1
        elif current is not None:
            if raw.startswith("+"):
                current.added.append((new_line, raw[1:]))
                new_line += 1
            elif raw.startswith("-"):
                current.removed.append(raw[1:])
            else:  # context line
                new_line += 1
    return ExploredContext(files=files)
