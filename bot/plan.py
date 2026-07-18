"""Plan stage: decide which reviewers run and the finding budget.

Reviewers never decide their own scope; this stage does.
"""

from dataclasses import dataclass

from bot.explore import ExploredContext

SMALL_PR_LINES = 30
DEFAULT_BUDGET = 10
SMALL_PR_BUDGET = 5


@dataclass
class ReviewPlan:
    reviewers: list[str]
    budget: int


def plan(ctx: ExploredContext) -> ReviewPlan:
    reviewers: list[str] = []
    if ctx.source_changed:
        reviewers += ["logic", "tests", "style"]
        if ctx.risk_flags:
            reviewers.append("security")
    elif ctx.test_changed:
        reviewers.append("tests")  # test-only PRs can still delete/skip tests
    budget = SMALL_PR_BUDGET if ctx.changed_line_count < SMALL_PR_LINES else DEFAULT_BUDGET
    return ReviewPlan(reviewers=reviewers, budget=budget)
