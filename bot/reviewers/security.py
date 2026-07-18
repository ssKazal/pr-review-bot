"""SECURITY reviewer: exploitable patterns on changed lines. Blockers only."""

import re

from bot.explore import ExploredContext
from bot.findings import Finding

RULES = [
    (
        re.compile(r"\b(eval|exec)\("),
        "eval()/exec() on a dynamic value",
        "an attacker who controls the argument can execute arbitrary code in the process",
    ),
    (
        re.compile(r"shell\s*=\s*True"),
        "subprocess call with shell=True",
        "an attacker who controls any part of the command string can inject shell commands",
    ),
    (
        re.compile(r"(?i)\b(password|passwd|secret|token|api_key)\s*=\s*[\"'][^\"']+[\"']"),
        "Hardcoded credential committed to the repository",
        "anyone with read access to the repo (or its history) obtains the secret",
    ),
    (
        re.compile(r"\byaml\.load\((?!.*SafeLoader)"),
        "yaml.load without SafeLoader",
        "a crafted YAML document can instantiate arbitrary Python objects on load",
    ),
    (
        re.compile(r"\bpickle\.loads?\("),
        "pickle deserialization of untrusted data",
        "a crafted pickle payload executes arbitrary code during deserialization",
    ),
    (
        re.compile(r"(?i)f[\"'].*\b(select|insert|update|delete)\b"),
        "SQL built via f-string instead of parameters",
        "an attacker who controls an interpolated value can inject SQL",
    ),
    (
        re.compile(r"hashlib\.(md5|sha1)\("),
        "md5/sha1 used for hashing",
        "if used for passwords, brute-forcing the digest is computationally cheap",
    ),
]


def review(ctx: ExploredContext) -> list[Finding]:
    findings: list[Finding] = []
    for f in ctx.files:
        if f.classification not in ("source", "config", "ci"):
            continue
        seen: set[str] = set()
        for line_no, text in f.added:
            for pattern, summary, scenario in RULES:
                if summary not in seen and pattern.search(text):
                    seen.add(summary)
                    findings.append(
                        Finding("SECURITY", "blocker", f.path, line_no, summary, scenario)
                    )
    return findings
