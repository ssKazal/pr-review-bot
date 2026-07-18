# Live Evidence — captured from the real GitHub Actions runs

Everything here is raw output pulled from GitHub with `gh` after the workflows
ran on the live PR and issue. Nothing is reconstructed by hand.

| File | What it shows |
|---|---|
| `pr1-review-comment.md` | The PR Review Bot's actual comment on PR #1 |
| `issue2-triage.json` | Labels + triage comment applied to Issue #2 |
| `autofix-comment.md` | The auto-fix bot's comment on PR #1 after the label gate |
| `workflow-runs.txt` | `gh run list` output for all workflow runs |

Live links:
- PR: https://github.com/ssKazal/pr-review-bot/pull/1
- Issue: https://github.com/ssKazal/pr-review-bot/issues/2
- Actions: https://github.com/ssKazal/pr-review-bot/actions
