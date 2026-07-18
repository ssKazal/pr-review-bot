### 🤖 PR Review Bot

❌ **Changes requested** — blocking issues found.

- **[LOGIC/blocker]** `app/discounts.py:9` — Mutable default argument. _Failure scenario:_ the default object is created once and shared across calls, so state from one call leaks into the next.
- **[LOGIC/blocker]** `app/discounts.py:10` — Comparison with == None instead of is None. _Failure scenario:_ an object overriding __eq__ can compare equal to None and take the wrong branch.
- **[SECURITY/blocker]** `app/discounts.py:15` — eval()/exec() on a dynamic value. _Failure scenario:_ an attacker who controls the argument can execute arbitrary code in the process.
- **[TESTS/warning]** `app/discounts.py:1` — Source changed with no test change: app/discounts.py. _Failure scenario:_ a regression in this change would not be caught by the suite.

<sub>Categories per docs/REVIEW_LOGIC.md · findings anchor to changed lines only</sub>

