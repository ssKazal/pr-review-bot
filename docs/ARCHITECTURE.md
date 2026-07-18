# Subagent Architecture

The review is split across narrow subagents. Each exists to solve a specific
problem — either isolating context (so the main session never floods) or
isolating judgment (so each check stays sharp and verifiable).

```
                        ┌─────────────────────┐
      PR diff ────────► │  pr-explorer        │  reads diff + surrounding code,
                        │  (Explore subagent) │  returns a compact PR summary
                        └─────────┬───────────┘
                                  │ explored context (facts, not files)
                        ┌─────────▼───────────┐
                        │  pr-planner         │  decides WHICH reviewers run
                        │  (Plan subagent)    │  and sets the finding budget
                        └─────────┬───────────┘
                 ┌────────────────┼────────────────┬───────────────┐
        ┌────────▼──────┐ ┌───────▼───────┐ ┌──────▼───────┐ ┌─────▼──────┐
        │ logic-reviewer│ │ security-     │ │ test-coverage│ │ style-     │
        │               │ │ reviewer      │ │ -reviewer    │ │ reviewer   │
        └────────┬──────┘ └───────┬───────┘ └──────┬───────┘ └─────┬──────┘
                 └────────────────┴───(parallel)───┴───────────────┘
                                  │ structured findings (JSON)
                        ┌─────────▼───────────┐
                        │  reporter           │  dedupe, rank, budget, post
                        └─────────────────────┘
```

## Why each subagent exists

| Subagent | Why it exists |
|---|---|
| **pr-explorer** | Reading a diff plus every touched file's surroundings is the most token-hungry part of a review. Done in the main session it would flood the window; done here, only a ~40-line factual summary comes back. It makes **no judgments** — it reports what changed, what kind of files, and whether tests moved with the code. |
| **pr-planner** | Prevents wasted, noisy passes. A docs-only PR doesn't need a security review. The planner turns the explorer's facts into a run list + finding budget. Keeping planning separate from reviewing means no reviewer ever decides its own scope (a reviewer asked "should you run?" always says yes). |
| **logic-reviewer** | Correctness bugs need line-level pattern reasoning. Isolated so its instructions can be strict ("only these patterns, only changed lines") without competing with other goals in one prompt. |
| **security-reviewer** | Security findings are blockers with different escalation than style nits; a dedicated reviewer keeps its recall high without inflating everything else to blocker severity. |
| **test-coverage-reviewer** | Works on *relationships between files* (source changed vs. tests changed), not line patterns — a different shape of analysis than the other reviewers. |
| **style-reviewer** | Deliberately quarantined: style is where review bots get noisy. Fencing it into its own subagent with nit-only severity and a tiny rule set keeps noise out of the blocker channel. |

Each reviewer receives **only** the explored context and its own rule set, and
returns findings in one fixed JSON shape (`category, severity, file, line,
summary, failure_scenario`), so the reporter can merge them mechanically.

## Two implementations, one architecture

1. **Claude Code subagents** (`.claude/agents/*.md`) — used during development
   and for on-demand deep review from a Claude Code session.
2. **Deterministic engine** (`bot/`) — the same pipeline (`explore → plan →
   reviewers (parallel) → report`) implemented in Python, so CI runs with only
   `GITHUB_TOKEN` and no model API key. This is what GitHub Actions deploys;
   it is also what the TDD suite in `bot_tests/` pins down.
