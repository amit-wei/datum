# Handoff

Where things stand and what is next. Rewritten each session, committed last. What was done
is in `git log`; what was agreed is in `docs/design-notes.md`.

**State (2026-12-01):** #57 is closed: new section "Flowdown, design evaluation and cases"
in the design notes (a requirement lives at the lowest part that can fully prove it; a
child writes its own; the parent sets interfaces and budget totals, children propose
shares; one design evaluation over the tree in scope, then cases, then build; the
increment step after the product's synthesis). Also agreed and recorded in the Parts
section: **resolution** (a part's purpose sets its detail; what only comes up on the way
waits for a child or, on a stop, for requirements and design) and **later steps check the
split** (now in `requirements` and its reviewer). The router's staleness is per step.
Skills and schemas do not yet follow #57: that is #86. Loop control after the evaluation
is #85 (ideas only, deliberately not now).

**Logbook rerun (#78), `experiments/2026-11-30-logbook-rerun/`.** One run,
`logbook-r1-22637c` in `~/.cache/datum-experiments/2026-11-30-logbook-rerun/`, paused
after the product and one child (`account-access`). $16.76 recorded (a turn cut by the
plan limit is not counted). `results/` is collected locally and **not committed**: scan it
for personal details first. README "Result" not written yet.
- Product: functional analysis and splitting closed; 5 children (records, rules,
  logbook-export, account-access, device-sync). 30 functions at close, 35 after the child
  reopened it.
- **Resolution failed on the product:** recovery, change sign-in details, sign out, and
  the locked-unsynced-flights behaviour reached its functions and a scenario. Cause not
  traced: the #66 record asks for these things, so the simulated builder may have
  pushed them in.
- `account-access` stopped (10 functions; one decision, the sign-in service, touches
  all). The judge: stop sound; both parts "partly" at their resolution.
- The child reopened the product's functional analysis (contact email, saving after
  deletion) with agreement, which is going back working. But it then edited the
  product's `parts.yaml`, and the product's splitting was never reopened: a stale step
  missed (in #86).
- Recursion is not yet tested: the one child stopped at once.

**Next:**
1. **Learn from the run** (Amit's choice, start here): read the product session's
   transcript and `builder.jsonl` to trace who first raised the account detail (agent or
   simulated builder), and whether `grilling` or the reviewer should have caught it.
   Then decide whether the resolution wording or the rig needs a change. Write the
   README result; commit `results/` after the scan.
2. Decide whether to run a second child (`records` or `device-sync`) to test splitting
   again and the end of recursion. Ask Amit with the expected cost first; he said to
   stand by on the run.
3. #86: apply #57 to the router, `requirements` and the schemas; then requirements and
   its reviewer (#80, #79 where they touch the same text); then synthesis (#44).

**Watch:**
- `requirements` still calls itself step 2 and stops on requirements from a parent (#86).
- Five old experiment fixtures fail the validator (`parts.yaml` predates part IDs). Leave them.
- The router names reviewers that do not exist yet. Trim the skills after v0.1.0.

**How to work:** before proposing a rule, read the design-notes sections it touches. Use no
term the notes or glossary do not define. Tests run on Sonnet; state a test's expected
cost and get Amit's go before every batch. "The builder" is the datum role; when the text
means Amit, write Amit. Keep the deduper and the logbook out of skill examples. Scripts
run with `uv run`. Give mechanical work to a cheaper subagent. Leave dates and schedule
to Amit.
