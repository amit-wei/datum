# Handoff

Where things stand and what is next. Rewritten each session, committed last. What was done
is in `git log`; what was agreed is in `docs/design-notes.md`.

**State (2026-12-02):** #86 is closed: the router, `requirements`, the schemas and the
validator follow #57. New position **P15: an answer is one rule for every case, or no
rule** (no carve-outs). Agreed on the way, all in the design notes:
- The top part has a PRT ID (the one entry of `.datum/model/parts.yaml`);
  `contributes_to` is optional.
- Interfaces (`IFC-`, no name) and externals (`EXT-`) have schemas. Function `from`/`to`
  name an ID (`FUN-` of this part, `PRT-` or `EXT-`).
- Reference rules are one rule each: `of: IFC` names an interface whose `between`
  includes this part; `parent: REQ` names a requirement one part up.
- The parent writes interfaces and totals. Each end writes its own requirements on an
  interface, budget shares included. An end-to-end requirement is the parent's own
  performance requirement.
- Any step that names an outside thing not yet in the model writes its `EXT-`. A part
  reads all of its parent.
- Staleness: a step goes stale when an earlier step's files change after it closed.
- The design evaluation starts once every part in scope has closed synthesis.

#87 is closed, applying the logbook rerun's lessons (trace in
`experiments/2026-11-30-logbook-rerun/README.md`):
- one resolution rule for every step and check, whoever raises the detail;
- a step changes only its own part's files;
- a validator error for a split part's function with no contributing child;
- the rig's skip test uses staleness, and `check.py` scrubs session IDs.

The rerun's results are committed, without the transcripts.

**Next:**
1. Decide whether to rerun the logbook product (and one more child) to test #87's
   resolution rule and recursion. Ask Amit with the expected cost first.
2. Requirements and its reviewer: #80, and #79 where it touches the same text. Then
   synthesis (#44), which now owns interfaces' callable form and `justified_by: ADR`.
3. Sort #89 (the top part's remaining special cases: `serves` vs `parent`, "the
   product" branches in grilling, splitting and reviewers) and #90 (how children
   negotiate budget shares). Both have no milestone yet.

**Watch:**
- All 30 experiment fixtures fail the validator now (free-text `from`/`to`). They are
  records: leave them.
- How design evaluation and cases sit in `steps.yaml` and go stale is open (#48, #49).
- #88 (v0.2.0): enforce "own part's files only" by code instead of prompt.
- The router names reviewers that do not exist yet. Trim the skills after v0.1.0.

**How to work:** apply P15 to every proposal and to every agent's choices; tell agents
"one rule or none, report anything else as a question", or they add guards. Read the
design-notes sections a rule touches before proposing it. Agents work on branches and
report back; Amit reviews the diff with the session. Tests run on Sonnet; state a test's
expected cost and get Amit's go before every batch. Keep the deduper and the logbook out
of skill examples. Scripts run with `uv run`. Leave dates and schedule to Amit.
