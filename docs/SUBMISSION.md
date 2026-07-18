# Submission — From Review Logic to a Deployed PR Bot

Target repository: **https://github.com/ssKazal/pr-review-bot** — private;
created for this assignment (a Python app with an 18-test suite, plus the
review bot itself). Grant the grader read access, or see `docs/evidence/` for
the raw captured output of every live run.
Live PR reviewed end-to-end by the bot: **PR #1** · Triage demo: **Issue #2**.

| Deliverable | Where |
|---|---|
| (a) Review logic definition | [REVIEW_LOGIC.md](REVIEW_LOGIC.md) |
| (b) Subagent architecture | [ARCHITECTURE.md](ARCHITECTURE.md) + `.claude/agents/*.md` |
| (c) Context management strategy | [CONTEXT_MANAGEMENT.md](CONTEXT_MANAGEMENT.md) |
| (d) TDD tests | `bot_tests/` (28 tests + 5 fixture PRs) |
| (e) Refactoring notes | [REFACTORING_NOTES.md](REFACTORING_NOTES.md) |
| (f) GitHub Actions workflows | `.github/workflows/pr-review.yml` (+ ci, auto-fix, issue-triage) |
| (g) Live evidence | §7 below + `docs/evidence/` |

## 1. How the steps were executed

1. **Target repo** — `ssKazal/pr-review-bot`: cart + inventory modules, 18
   behavioral tests, pushed to GitHub before any bot work started.
2. **Review logic** — four categories (LOGIC, SECURITY, TESTS, STYLE) with
   explicit noise rules: changed-lines-only, concrete-failure-scenario-or-silent,
   a per-PR finding budget, dedupe, and scope-aware skipping. See (a).
3. **Subagent architecture** — `pr-explorer` (context gathering) → `pr-planner`
   (scope + budget) → four narrow reviewers (parallel) → reporter. Each
   subagent's reason-to-exist is argued in (b).
4. **Explore subagent** — defined in `.claude/agents/pr-explorer.md`, validated
   live: run against the `feature/discount-codes` branch it returned a <40-line
   factual summary (intent, per-file classification, hunk→symbol mapping,
   source-vs-test matrix, risk flags `eval`, mutable default, `== None`) with
   no raw diff and no judgments — exactly the contract.
5. **Review subagents** — the four `.claude/agents/*-reviewer.md` definitions,
   mirrored by the deterministic engine in `bot/reviewers/` that CI deploys
   (runs with `GITHUB_TOKEN` only — no model key needed in CI). Both flavors
   emit one fixed JSON finding shape.
6. **Context management** — see (c); headline rule: *raw bytes stay at the
   edge; only distilled facts travel between stages.*
7. **TDD** — `bot_tests/` written first against fixture diffs with known
   seeded bugs (mutable default, bare except, `eval`, `shell=True`, hardcoded
   secret, deleted/skipped tests). Red phase: 5 collection errors. Green
   phase: engine implemented until **57/57 tests pass** (18 app + 39 bot).
8. **Refactor** — legacy `InventoryManager.do_op` God-method → named methods
   with a compat shim; a subtle `qty=0`-on-missing-key behavior difference was
   caught by the discipline and preserved. See (e).
9. **Parallelism** — (i) the deployed runner fans reviewers out via
   `ThreadPoolExecutor` (pinned by `test_reviewers_run_in_parallel`);
   (ii) during development, the Explore subagent and two reviewer subagents ran
   as background parallel sessions while the main session built the CI
   workflows — the logic and security reviews of PR #1 cost zero main-session
   wall-clock time.
10. **GitHub Actions** — `pr-review.yml` triggers on `pull_request`, rebuilds
    the diff, runs the bot, posts one sticky comment (updated, not duplicated,
    on each push). Security posture: `pull_request` not `pull_request_target`;
    least-privilege permissions per workflow; no third-party actions; no
    secrets beyond the ephemeral `GITHUB_TOKEN`.
11. **Auto-fix + triage** —
    - *Automatic*: issue labeling + priority + a triage comment
      (`issue-triage.yml`; issue text passed via env vars, never interpolated —
      injection-safe).
    - *Human-gated*: auto-fix runs **only** when a maintainer applies the
      `auto-fix` label (the label is the approval). It applies only mechanical
      behavior-preserving transforms (`== None`→`is None`, bare `except:`→
      `except Exception:`), pushes **only if the full suite is green**, and
      never touches fork PRs.
12. **Live run** — see §7.

## 2. Subagent runs on the live PR (development-side evidence)

- **pr-explorer** returned the bounded factual summary described in §1.4.
- **logic-reviewer** (parallel, background) returned exactly two JSON blocker
  findings: mutable default `applied=[]` (with the shared-list failure
  scenario) and `== None`.
- **security-reviewer** (parallel, background) traced the `eval` data flow and
  returned one JSON blocker: `eval()` on a non-literal rule string, with an
  attacker scenario. It correctly declined to file theoretical hardening advice.

## 3. Independent agreement between the two implementations

A useful validation fell out of running both flavors on the same PR: the
Claude Code reviewer **subagents** and the deterministic **CI engine** were
developed against the same `REVIEW_LOGIC.md` but share no code — and they
converged on the same blockers for `app/discounts.py` (mutable default,
`== None`, `eval`). The subagents additionally showed the discipline the spec
asks for: the security reviewer traced data flow before filing, and declined
to add hardening advice it couldn't tie to an attack.

## 4. A real failure, found and fixed

The first push of `auto-fix.yml` failed CI immediately. The run had **zero
jobs**, which meant a workflow-file validation error rather than a step
failure — a multi-line `git commit -m` message inside a `run:` block broke the
YAML block scalar. Confirmed locally with `yaml.safe_load` (the other three
workflows parsed fine), fixed with `-m`/`-m`, and re-validated before pushing.
Worth recording because it is the exact failure mode the assignment's CI step
invites, and because the diagnosis came from *jobs == 0*, not from guessing.

A second CI-mechanics issue followed: applying the `auto-fix` label produced no
run at all. Cause — the PR's head branch was cut before `.github/workflows/`
existed, and a `pull_request`-triggered workflow must exist in the PR's own
head for the event to have anything to run. Fixed by merging `main` into the
feature branch, after which the `labeled` event fired normally. Both incidents
are the same lesson: with Actions, "nothing happened" is a distinct and
common failure signal from "the job failed," and it points somewhere else.

## 7. Live end-to-end evidence

Raw captures in `docs/evidence/` (pulled with `gh`, not hand-written).

### 7a. PR Review Bot on live PR #1 — ✅ ran, posted, correct

The `PR Review Bot` workflow triggered on PR open and posted:

```
### 🤖 PR Review Bot

❌ **Changes requested** — blocking issues found.

- **[LOGIC/blocker]** `app/discounts.py:9` — Mutable default argument. _Failure scenario:_ the default object is created once and shared across calls, so state from one call leaks into the next.
- **[LOGIC/blocker]** `app/discounts.py:10` — Comparison with == None instead of is None. _Failure scenario:_ an object overriding __eq__ can compare equal to None and take the wrong branch.
- **[SECURITY/blocker]** `app/discounts.py:15` — eval()/exec() on a dynamic value. _Failure scenario:_ an attacker who controls the argument can execute arbitrary code in the process.
- **[TESTS/warning]** `app/discounts.py:1` — Source changed with no test change: app/discounts.py. _Failure scenario:_ a regression in this change would not be caught by the suite.

<sub>Categories per docs/REVIEW_LOGIC.md · findings anchor to changed lines only</sub>
```

All four seeded defects caught, correctly categorized and ranked, each with a
failure scenario, each anchored to a changed line — and nothing else reported.
The noise rules held on a real PR.

### 7b. Issue triage on live Issue #2 — ✅ automatic

Labels applied: `bug`, `priority:high`. Comment posted:

> 🤖 **Automatic triage** — labeled `bug`, priority **high**.
> This labeling was applied automatically from title/body keywords. Closing,
> assigning, or changing priority requires a human maintainer.

The high-priority escalation came from "crashes" + "production" in the text.
The comment states plainly which actions were automatic and which are not.

### 7c. Auto-fix on live PR #1 — ✅ human-gated

Triggered only after the `auto-fix` label was applied by a human; the bot does
nothing on an unlabeled PR. It then pushed commit `6aea473`:

```
🤖 **Auto-fix applied** — triggered by the human-applied `auto-fix` label
(that label is the approval gate).

app/discounts.py: line 10: == None → is None
bot/autofix.py: line 4: == None → is None
applied 2 fix(es)

Full test suite ran green after these fixes.
```

It fixed the `== None` blocker and correctly **left the `eval` blocker and the
mutable default alone** — neither has a behavior-preserving mechanical rewrite,
so both remain human work. That restraint is the design working as intended.

### 7c-bis. The auto-fixer found a bug in itself

The second line of that output is a genuine defect, not a success: `bot/autofix.py`
line 4 is *prose inside the module's own docstring* describing the `== None`
rule. The regex guard excluded single- and double-quoted literals but not
triple-quoted strings or comments, so the bot rewrote its own documentation
into the nonsense "`is None` → `is None`". The test suite stayed green because
docstring prose has no runtime behavior — which is exactly why this class of bug
survives a test gate.

Fixed properly (commit `c1488e2`): the regex guard was replaced with
`tokenize`-based span protection that excludes every STRING and COMMENT token,
and unparseable sources are now skipped rather than rewritten blind. Four
regression tests were written first (red), then the fix (green) — 61 tests now
pass. The fixer run against itself now reports `applied 0 fix(es)`.

Reported here rather than quietly patched because it is the most instructive
result of the whole exercise: an auto-fixer that edits source text will
eventually edit text that only *looks* like source, and a green test suite will
not tell you. It is also the argument for the human gate — had this run
unlabeled and unattended across a repository, it would have silently corrupted
documentation everywhere the pattern appeared in prose.

### 7d. Workflow runs

See `docs/evidence/workflow-runs.txt`.

## 8. Automatic vs. human-approved — the boundary

| Action | Mode |
|---|---|
| Posting the PR review comment | **Automatic** on every PR |
| Issue labeling + priority + triage comment | **Automatic** on issue open |
| Applying mechanical fixes (`== None`, bare `except:`) | **Human-gated** — requires the `auto-fix` label |
| Pushing a bot commit to the PR branch | **Human-gated** + only if the full test suite passes |
| Closing/assigning issues, merging, overriding priority | **Human only** — the bot never does this |
| Fixing anything requiring judgment (the `eval` blocker) | **Human only** — stays a review finding |

The `eval` blocker is the clearest illustration: the bot flags it and refuses
to touch it, because no mechanical rewrite of that line is behavior-preserving.
