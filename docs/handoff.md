# Handoff

Where things stand and what is next. Rewritten each session, committed last. What was done
is in `git log`; what was agreed is in `docs/design-notes.md`.

**State (2026-11-30):** the `splitting` step exists: skill
(`skills/in-progress/splitting/`), reviewer (`agents/review-splitting.md`), router map
(six steps), glossary terms, and the decision and part schemas with validator rules
(#46: `ADR-` decision, `PRT-` part IDs, `steps.yaml` points to the split decision).
Agreed and recorded in the design notes' parts section: hazards are not a splitting
input; no proven or novel kind of child (the stop rule is the only test; known shapes
come in through the researcher check); one decision per part on split or stop, later
changes to the cut are their own decisions. #46 and #78 stay open.

**Test #83 (splitting on manufactured samples), paused for Amit's usage budget.** Rig and
7 samples in `experiments/2026-11-29-splitting-test/` (README: method). No reference
cuts: judged qualitatively. Run folders live in
`~/.cache/datum-experiments/2026-11-29-splitting-test/runs/`.
- Done: bakery-orders r1-r3, all ended. All three made the same cut: catalogue, orders,
  delivery slots (model test) and payments (change test: provider may change). Seen by
  hand: r2's reason runs into requirements and provider choice (TBD time limits, Stripe);
  decisions are long (10-11 alternatives). r2 and r3 added functions (slot hold).
- Agreed with Amit: run **only two more runs, one each, then stop**: `greenhouse-r1-7ea7e4`
  (hardware; nothing says what will change, so the grilling path) and
  `community-clinic-r2-7c1861` (the AI phone agent; reset and clean). Do not run the
  others. From the test folder:
  `uv run run.py greenhouse-r1-7ea7e4`, then `uv run run.py community-clinic-r2-7c1861`,
  then `uv run check.py --judge`. Before starting, tell Amit the expected cost (bakery
  runs cost $3-4 each; the clinic is larger) and wait for his go. The other runs carry a
  failed usage-limit result or none; check.py measures only ended runs.
- Then: read every summary by hand (lesson 13), write the README's result, open issues
  for findings that outlive the session, commit `results/` after scanning it for
  anything personal.

**Next, after the test:**
1. Fix what the test shows in `splitting` and its reviewer.
2. **Functional analysis, `writing-functions`, grilling and the functional-analysis
   reviewer:** apply the parts section (`writing-functions` still says splitting is
   synthesis's job). Fold in #79 only where it touches the same text.
3. **Rerun functional analysis plus splitting on the logbook** with a simulated builder
   answering from Amit's #66 answers; compare with #66. `collect.py` is fixed.
4. **Grill #57,** then requirements and its reviewer (#80 if it touches the same text);
   then synthesis (#44).

**Watch:**
- Five old experiment fixtures fail the validator now: their `parts.yaml` predates part
  IDs. They are records; leave them.
- The skills grew with recent fixes. Trim after v0.1.0, not now.
- The router names reviewers that do not exist yet (synthesis, design evaluation, cases,
  build).

**How to work:** before proposing a rule, a step's shape or a grilling question, read
the design-notes sections it touches and build from them; mark only what is new. Use no
term the notes or glossary do not define. Before writing a skill or agent, agree its
method and sources and check the draft against the writing guide
(`research/2026-10-18-stance.md` Q3). Tests run on Sonnet; state a test's expected cost
and get Amit's go before every batch. "The builder" is the datum role; when the text
means Amit, write Amit. Keep the deduper and the logbook out of skill examples. Scripts
run with `uv run`, never `python3`. Give mechanical work to a cheaper subagent. Leave
dates and schedule to Amit.
