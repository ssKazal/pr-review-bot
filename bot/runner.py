"""Orchestrator: explore → plan → reviewers (parallel) → report.

CLI:  python -m bot.runner --diff-file pr.diff --output comment.md
"""

import argparse
import sys
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass

from bot.explore import explore
from bot.plan import plan
from bot.report import render, verdict_of
from bot.reviewers import logic, security, style, tests_cov

REVIEWERS = {
    "logic": logic.review,
    "security": security.review,
    "tests": tests_cov.review,
    "style": style.review,
}


@dataclass
class ReviewResult:
    verdict: str  # blocker | comment | clean
    markdown: str
    reviewers_run: int
    parallel: bool


def run_review(diff_text: str) -> ReviewResult:
    ctx = explore(diff_text)
    review_plan = plan(ctx)
    findings = []
    parallel = len(review_plan.reviewers) > 1
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = [pool.submit(REVIEWERS[name], ctx) for name in review_plan.reviewers]
        for future in futures:
            findings.extend(future.result())
    return ReviewResult(
        verdict=verdict_of(findings),
        markdown=render(findings, review_plan.budget),
        reviewers_run=len(review_plan.reviewers),
        parallel=parallel,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the PR review bot on a diff")
    parser.add_argument("--diff-file", help="unified diff file (default: stdin)")
    parser.add_argument("--output", help="write the review comment markdown here")
    parser.add_argument(
        "--fail-on-blocker", action="store_true", help="exit 1 if blockers were found"
    )
    args = parser.parse_args()

    diff_text = (
        open(args.diff_file).read() if args.diff_file else sys.stdin.read()
    )
    result = run_review(diff_text)
    if args.output:
        with open(args.output, "w") as out:
            out.write(result.markdown + "\n")
    print(result.markdown)
    print(f"\nverdict={result.verdict} reviewers={result.reviewers_run}", file=sys.stderr)
    return 1 if (args.fail_on_blocker and result.verdict == "blocker") else 0


if __name__ == "__main__":
    raise SystemExit(main())
