"""Issue triage: deterministic labels + priority from title/body keywords.

Labeling and the triage comment are AUTOMATIC actions. Closing, assigning,
or reprioritizing beyond this remains a human decision.

CLI:  python -m bot.triage "<title>" "<body>"   → prints JSON
"""

import json
import re
import sys

LABEL_KEYWORDS = {
    "security": r"security|vulnerab|inject|xss|csrf|leak|exploit|token|credential",
    "bug": r"crash|error|broken|fail|exception|traceback|\bbug\b|regression",
    "enhancement": r"feature|enhancement|\badd\b|support|request|improve",
    "question": r"\bhow\b|\bwhat\b|\bwhy\b|question|\?",
}

HIGH_PRIORITY = r"crash|security|vulnerab|data loss|urgent|production|leak|exploit"


def triage(title: str, body: str) -> dict:
    text = f"{title}\n{body}".lower()
    labels = [label for label, pattern in LABEL_KEYWORDS.items() if re.search(pattern, text)]
    if not labels:
        labels = ["needs-triage"]
    priority = "high" if re.search(HIGH_PRIORITY, text) else "normal"
    comment = (
        f"🤖 **Automatic triage** — labeled `{', '.join(labels)}`, priority **{priority}**.\n\n"
        "This labeling was applied automatically from title/body keywords. "
        "Closing, assigning, or changing priority requires a human maintainer."
    )
    return {"labels": labels, "priority": priority, "comment": comment}


def main() -> int:
    title = sys.argv[1] if len(sys.argv) > 1 else ""
    body = sys.argv[2] if len(sys.argv) > 2 else ""
    print(json.dumps(triage(title, body)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
