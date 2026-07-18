# Context Management Strategy

Context is treated as a budgeted resource at every hop of the pipeline. The
guiding rule: **raw bytes stay at the edge; only distilled facts travel.**

## 1. The main session never reads the diff

All diff reading happens inside the Explore stage (the `pr-explorer` subagent /
`bot/explore.py`). What crosses back into the orchestrator is a bounded summary
(target < 40 lines): file classifications, hunk→function mapping, the
source-vs-test matrix, and factual risk flags. A 2,000-line diff and a 20-line
diff cost the orchestrator the same context.

## 2. Stage-to-stage contracts are typed and small

- Explorer → Planner: the factual summary only (never file contents).
- Planner → Reviewers: a run list, a finding **budget**, and a one-line focus
  note per reviewer — not the summary re-explained.
- Reviewers → Reporter: a fixed JSON finding shape. Free-text prose is
  disallowed, which both caps size and makes outputs mechanically mergeable.

## 3. Each reviewer sees only its slice

Reviewers receive the explored context plus **their own rule set only**. The
security reviewer never carries style rules and vice versa. Narrow inputs keep
each subagent's attention (and token spend) on its one job — this is why the
outputs stay sharp enough to verify.

## 4. Findings are budgeted, not streamed

The planner sets a per-PR budget (10 default, 5 for small PRs). The reporter
enforces it after dedupe and severity ranking, replacing overflow with a count.
This bounds the final comment size regardless of how pathological the PR is.

## 5. Parallelism instead of accumulation

Reviewers run in parallel (subagents in separate context windows; threads in
the deterministic engine). Their intermediate reasoning never lands in one
shared window — only the merged JSON does.

## 6. In the development session itself

While building this project, the same discipline applied: exploration of the
target PR was delegated to a subagent that returned a summary; long test runs
went to background tasks; and the main session kept only decisions, not
transcripts of tool output.
