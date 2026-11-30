# Handoff

Where things stand and what is next. Rewritten each session, committed last. What was done
is in `git log`; what was agreed is in `docs/design-notes.md`.

**State (2026-11-30):** the `splitting` step exists: skill
(`skills/in-progress/splitting/`), reviewer (`agents/review-splitting.md`), router map
(six steps), glossary terms, and the decision and part schemas with validator rules
(#46: `ADR-` decision, `PRT-` part IDs, `steps.yaml` points to the split decision).
Agreed and recorded in the design notes' parts section: hazards are not a splitting
input; no proven or novel kind of child (the stop rule is the only test); one decision
per part on split or stop, later changes to the cut are their own decisions; units may
nest; no test-level names; "likely to change" also from design knowledge, and "no
preference" is neither evidence nor agreement; no trust-boundary split criterion.

**Tests of splitting (#83, done).** Results in the README of each folder under
`experiments/` (`2026-11-29-splitting-test/`, `2026-11-30-splitting-scale/`); run
folders in `~/.cache/datum-experiments/`.
- Small samples (3 of 7 run): bakery cut the same way 3 times (pair agreement 0.99).
  Greenhouse stopped on "no preference" answers; clinic recorded `agreed` on one and made
  Class I gaps without a yes. Both fixed (`6d31eac`); reruns split sensibly, the clinic
  now `proposed` with 1 function changed instead of 11.
- Large samples, one run each, before the fixes: transit child split in 5 (reference 7), recursion works;
  Pendentive's top part split in 8, recovering 7 of its 11 systems unprompted.

**Open:** #78 stays open until the logbook rerun tests recursion and the stop rule at
the leaves. #46 stays open (trade studies, with synthesis). #84 (long decisions) is
parked.

**Next:**
1. **Functional analysis, `writing-functions`, grilling and the functional-analysis
   reviewer:** apply the parts section (`writing-functions` still says splitting is
   synthesis's job). Fold in #79 only where it touches the same text.
2. **Rerun functional analysis plus splitting on the logbook** with a simulated builder
   answering from Amit's #66 answers; compare with #66. `collect.py` is fixed.
3. **Grill #57,** then requirements and its reviewer (#80 if it touches the same text);
   then synthesis (#44).

**Watch:**
- Five old experiment fixtures fail the validator now: their `parts.yaml` predates part
  IDs. They are records; leave them.
- The skills grew with recent fixes. Trim after v0.1.0, not now.
- The router names reviewers that do not exist yet (synthesis, design evaluation, cases,
  build).
- Synthesis must decide how nested units are stored.

**How to work:** before proposing a rule, a step's shape or a grilling question, read
the design-notes sections it touches and build from them; mark only what is new. Use no
term the notes or glossary do not define. Before writing a skill or agent, agree its
method and sources and check the draft against the writing guide
(`research/2026-10-18-stance.md` Q3). Tests run on Sonnet; state a test's expected cost
and get Amit's go before every batch. "The builder" is the datum role; when the text
means Amit, write Amit. Keep the deduper and the logbook out of skill examples. Scripts
run with `uv run`, never `python3`. Give mechanical work to a cheaper subagent. Leave
dates and schedule to Amit.
