# Review Logic Definition

What the bot checks in a pull request, and — equally important — what it does **not**
comment on. A "good review" here means: every finding names a concrete failure
scenario, anchors to a changed line, and would change what the author does next.

## Categories

### 1. LOGIC — correctness errors (severity: blocker)
Patterns that produce wrong results or crashes:
- Mutable default arguments (`def f(x=[])`)
- Bare `except:` that swallows all errors including `KeyboardInterrupt`
- `== None` / `!= None` instead of `is None` / `is not None`
- Assignment to a variable immediately shadowed / unused conditional branches
- Off-by-one loops (`range(len(x) - 1)` used to visit every element)
- Division by a value with no zero guard in the same function

### 2. SECURITY — exploitable patterns (severity: blocker)
- `eval()` / `exec()` on any argument that is not a literal
- `subprocess` with `shell=True`
- Hardcoded secrets (assignments to names matching `password|secret|token|api_key` with a string literal)
- `yaml.load` without `SafeLoader`; `pickle.loads` on external data
- SQL built via string formatting / f-strings instead of parameters
- `md5`/`sha1` used for password hashing

### 3. TESTS — missing or weakened coverage (severity: warning)
- Source files under `app/` or `bot/` changed with **no** change under `tests/` or `bot_tests/`
- Test functions deleted, or `@pytest.mark.skip` / `xfail` added
- New public function/class added with no test referencing its name

### 4. STYLE — maintainability (severity: nit)
- `print()` left in library code (not scripts/tests)
- New function longer than 50 statements
- `TODO`/`FIXME` introduced without an issue reference

## Noise rules (what keeps the bot useful)

1. **Changed lines only.** Findings must anchor to a line the PR touched; the bot
   never audits pre-existing code it happens to see.
2. **Concrete or silent.** Every finding carries file, line, and a one-sentence
   failure scenario. No "consider…" advice without a scenario.
3. **Budget.** At most 10 findings per PR, ordered blocker → warning → nit; the
   rest are summarized as a count. A wall of nits buries the one blocker.
4. **No restating the diff.** The bot never describes what the PR does; the diff
   already says that.
5. **Deduplicate.** The same rule firing on adjacent lines of one hunk reports once.
6. **Scope-aware.** Docs-only or CI-only PRs skip LOGIC/SECURITY/TESTS entirely
   (decided by the Plan stage).

## Verdicts

- Any **blocker** → review posts as `REQUEST_CHANGES`-style ❌ summary.
- Only warnings/nits → 💬 comment.
- Nothing found → a one-line ✅ so authors know the bot ran.
