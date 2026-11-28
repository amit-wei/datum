# Handoff

Where things stand and what is next. Rewritten each session, committed last. What was done
is in `git log`; what was agreed is in `docs/design-notes.md`.

**State (2026-11-28):** #78 is agreed in concept, in the design notes' "Parts, splitting
and the level of detail". In short: there are only parts; every function keeps its
requirements and risk at every part, and a requirement goes only to the detail a proof
and case at that part verify (Verification); so the split comes before requirements.
The engine per part is now 1 functional analysis, 2 **splitting** (split or stop,
children, allocation), 3 requirements, 4 synthesis, 5 design evaluation, 6 cases.
v0.1.0 recurses from the start; #57 (flowdown), #30 (thin increment) and #46 (decision
schema, needed to record split or stop) are in it. Research behind it:
`research/2026-11-28-levels-software.md` (software sources; ISO 15288/12207/29148 and
DO-178C not read). #82 opened: run mostly unattended, questions not blocking the work.
#78 stays open until the skills apply it.

**Next, in order:**
1. **Splitting skill, method first.** Bring Amit a draft method and a list of examples
   for `splitting` (split criteria, stop rule, the researcher check for a known
   solution), all from the agreed section; the skill teaches by examples more than by
   the rule. Then write it.
2. **Router:** the map gets the six steps; wording in parts, not levels.
3. **Functional analysis, `writing-functions`, grilling and the functional-analysis
   reviewer:** apply the section (the reviewer reports detail no proof at this part
   verifies). Fold in #79 only where it touches the same text.
4. **Rerun functional analysis plus splitting on the logbook** with a simulated builder
   answering from Amit's #66 answers; compare with #66 (36 functions, 204 requirements).
   Fix `collect.py`'s scrub first.
5. **Grill #57,** then requirements and its reviewer (#80 if it touches the same text);
   then synthesis (#44). The full rerun after synthesis exists.

**Watch:**
- `collect.py`'s scrub replaces the user name inside an email address instead of
  removing it; the transcripts are git-ignored for that reason.
- The skills grew with recent fixes. Trim after v0.1.0, not now.
- The evaluator still leans to the first set on close criteria; #54 reads a split as
  "no difference found".

**How to work:** before proposing a rule, a step's shape or a grilling question, read
the design-notes sections it touches (Positions, Verification, the level engine, the
step's own section) and build from them; mark only what is new. This session reinvented
agreed positions until Amit stopped it. Present a step's shape (goal, inputs, outputs,
end) before its rules, and use no term the notes or glossary do not define. Before
writing a skill or agent, agree its method and sources, research them (a general-purpose
subagent told to follow `agents/researcher.md`), and check the draft against the writing
guide (`research/2026-10-18-stance.md` Q3). Work always done by a subagent is an agent.
Fewest rules, no menus of ready-made reasons. "The builder" is the datum role; when the
text means Amit, write Amit. Keep the deduper out of skill and agent examples. Scripts
run with `uv run`, never `python3`. Before a test, read lessons 8-23 and base the rig on
the latest experiment folder. Give mechanical work to a cheaper subagent. Leave dates
and schedule to Amit.
