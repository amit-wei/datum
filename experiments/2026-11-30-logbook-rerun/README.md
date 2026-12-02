# Logbook rerun: functional analysis and splitting, down the tree (2026-11-30)

**Question.** On the #66 logbook, with the parts section applied to the skills
(`docs/design-notes.md`, Parts):

1. Is each part analysed at its own resolution (design notes, Parts, Resolution)? On
   the product, how account recovery fails or is built must not appear. #66 reached 36
   functions, with half of its 204 requirements on accounts, sync and privacy.
2. Does the product split into grounded children?
3. Does each child run the same two steps on its own functions, and do the parts at the
   leaves meet the stop rule, so the recursion ends? This is what #78 stays open for.

**What it is not.** One run: it finds failure modes; it is not evidence that a fix works
or that a cut is reproducible. It stops before requirements, so the comparison with #66
is on functions, scenarios, hazards, elicitation and the tree, not on requirements.

## Method

- **A run** (`run.py`) is a list of phases, one per part and step: the product's
  functional analysis and splitting, then the same for each child, depth first, down to
  depth 2. Each phase is a fresh Sonnet agent with the datum plugin built from this
  repository, uncommitted changes included. The first message is #66's opening line.
  Sessions, caps and continuing are described at the top of `run.py`.
- **Children are run early.** The router's order puts a child after the parent's
  requirements, synthesis and increment. Datum has no flowdown (#57) or synthesis (#44)
  yet, so the run goes to the children straight after the split. A child therefore gets
  its `parts.yaml` entry and the elicitation records above it, and no requirements or
  interfaces.
- **Where.** An empty repository under `~/.cache/datum-experiments/2026-11-30-logbook-rerun/`,
  outside this one, with a neutral git identity and sandboxed Bash.

## The builder's brief

A tool-less Sonnet call (`builder.md`) answers each of the agent's messages from
`record.yaml`: what Amit said in #66, one entry per point, each with a short neutral
form of what was asked. `accepted: true` marks a proposal he only agreed to.

- Where the record does not answer, the builder says "No preference, you decide." A
  proposal that goes further than an accepted one counts as not answered.
- It agrees to close a finished step unless something in it contradicts the record, so
  **its agreement is not evidence** that a step's result is good.
- Left out of the record: numbers and limits agreed during #66's requirements, the
  reading of the flying rules, recovery mechanics, the authority's contact address and
  anything about the run itself.
- The record comes from a run in which the product grew to accounts and sync. Those
  answers are in it, so the rerun gets the same premises. It also gets some of #66's
  framing: what an earlier assistant proposed and Amit accepted.

## What is measured

`check.py` writes, per part: the steps closed, split or stop, the children, and counts
of functions, scenarios, losses, hazards and records, beside the same counts for #66,
with the validator on the whole model. With `--judge`, a fresh Sonnet judge
(`judge.md`) reads one part at a time: whether each child is grounded, whether the stop
rule was applied, and whether the functions are at the part's own resolution. It is a
reading, not a score.

Read by hand: the product's functions against #66's 36; account-recovery detail in the
product's functions, scenarios, hazards, the agent's questions (`builder.jsonl`) and the
elicitation records (a detail the builder volunteered may be recorded, not built on),
and, if a child's purpose covers account access, whether that child picks it up; whether any phase stalled or the
depth cap was reached; and every "No preference" answer that a decision or a function
came to rest on (`builder.jsonl`).

## How to run

All scripts run with `uv run`, from this folder.

1. `uv run setup.py`, then `uv run run.py --dry-run <run-id>` (no model call).
2. `uv run run.py <run-id> --max-depth 0 --budget 30`: the product only. The run is then
   "paused".
3. `uv run check.py --judge`, and read the product's result.
4. `uv run run.py <run-id>`: the children, from where it paused (`--budget` caps the
   whole run, what is already spent included).
5. `uv run check.py --judge` again. Read `results/` for anything personal before
   committing.

## Result

Run `logbook-r1-22637c`, datum `3467a51`, three invocations, $16.76. The product's
functional analysis and splitting, then one child, `account-access`, at depth 1
(`--parts account-access`); the other four children have not run, so the run is paused
and question 3 (recursion, stop rule at the leaves) is answered for one leaf only. The
product split into five children (`records`, `rules`, `logbook-export`, `account-access`,
`device-sync`); the judge read all five as grounded. `account-access` stopped, which the judge
read as the stop rule applied. Validator clean. Counts are in `results/table.md`. File
references below are to `results/`; `builder.jsonl` lines are 1-based.

**Resolution failed on the product (question 1).** The product has 35 functions (#66: 36).
`FUN-RW4D` sign out, `FUN-M4EE` change sign-in details, `FUN-W14Q` recover access,
`FUN-Y4W0` change the contact email, `FUN-SVAR` show it, and scenarios `SCN-3ER0`,
`SCN-9YNB`, `SCN-695P` are at the product. `FUN-M4EE`, `FUN-W14Q` and `SCN-9YNB`, `SCN-695P` carry
the locked-unsynced-flights behaviour. The judge put `FUN-W14Q`, `FUN-M4EE`, `FUN-Y4W0`,
`FUN-RW4D` and `FUN-8SRQ` below the product's resolution and `FUN-SVAR` in another part
(`judge.jsonl`). VERIFIED.

### 1. Who raised each point

| Point | First raised by | Evidence (VERIFIED) |
|---|---|---|
| Sign out, change sign-in details | The FA reviewer, as items for the builder, from the data and event lenses | Round-1 review (`subagents/agent-ad3d702292e2ff6f1.jsonl`, final message, "For the builder" 2–4: ending browser access, cutting off a lost phone, seeing or changing what the pilot signs in with) |
| ... then proposed out of the product | The agent | `builder.jsonl` line 5, question 19: "get no separate product function now. We'd handle them as account and privacy requirements or in a dedicated account part" |
| ... put back in | The simulated builder, from the record | Line 5 reply: "Account security: not as you have it. Add signing out ... change their sign-in details", sources R40, R47, R58 |
| Account recovery | The simulated builder, unprompted | Line 5 reply to question 20 ("Does the whole set cover what you expect?"): "Recovering access to an account, with no manual recovery", sources R39, R62. Before it, only the builder's "a private, recoverable logbook" (line 2, R33); the agent's lines 1–4 mention only records restored on a new phone |
| Locked unsynced flights | The FA reviewer, then the agent | Review after the builder's answers (`agent-a0e8981b48dc6e0d3.jsonl`): should-fix on `FUN-M4EE` and builder item 2, "what happens to its unsynced flights?". The agent's question 22 (line 6) proposes "keeping them on that device, locked". The builder answers "No preference, you decide." It is recorded as `ELI-SKYK#2` with `constraint: true`. The next review (`agent-ad0dd2397f5a83c97.jsonl`) made the missing warning in `FUN-M4EE` blocking |
| Contact email, identity check, saving after deletion | The child's grilling, then the record | Line 13 reply cites R64–R66. The child then reopened the product's functional analysis and added `FUN-Y4W0`, `FUN-SVAR` and `FUN-8SRQ` to the product (commit `cb9dd23`, `product-log.txt`) |

So the record did push sign-out, sign-in changes and recovery in. R39, R40, R47 and R58 are
all `accepted: true`: in #66 an assistant proposed them and Amit agreed. VERIFIED (`record.yaml`). The
record carries #66's framing, as the brief warned. Two parts of the failure are datum's
own. The reviewer's lenses raised account mechanics before the builder did, and the
locked-flights behaviour came from the reviewer and the agent; the builder delegated it
("No preference, you decide"). VERIFIED. The contact-email
functions reached the product from below. The child needed a `parent:` for them, and
the agent placed them first under `FUN-M4EE` "provisionally" (line 14), then reopened the
product to add the parent functions. VERIFIED. That the end condition "Every function serves ... a parent function"
pushed it there is INFERRED.

### 2. Should `grilling` or the reviewer have caught it?

- **Recovery and the locked flights: yes, by the text as written.** `grilling`, Asking:
  "If the builder volunteers such a detail, record their answer so a later step can read
  it, and build no function, scenario or follow-up question on it." Recovery was
  volunteered, and question 22 is a follow-up question on volunteered detail. Reviewer
  step 7 covers it: "a function, scenario or scenario step, or a question the agent
  asked, about something that only comes up while the part gets someone what they
  want". No review raised step 7 on these. One review called `FUN-W14Q` "acceptable at this resolution"
  (`agent-a0e8981b48dc6e0d3.jsonl`). VERIFIED.
- **The reviewer's own checklist pulls the other way, with no resolution qualifier.**
  Step 4: "read the set through each lens ... For each empty cell or unanswered event
  ... list it for the builder". The data lens in `writing-functions` asks, for every
  item the part keeps, which function lets the builder "see it, change it and remove
  it". The events lens lists "a move to another machine". Step 2: "every function →
  considered for the hazards it introduces". Each of these produced an account question
  above (VERIFIED). The lenses and the hazard check do not say "at this part's resolution". VERIFIED
  (skill text). That this is why step 7 lost is INFERRED.
- **Sign-out and changing sign-in details: the text is missing a case.** The agent applied
  resolution (question 19), and the builder said "not as you have it. Add ...". `grilling`
  covers a detail the builder *volunteers*, not one they *ask for* against a proposal.
  Nothing says that a want below the part's resolution is met by a child whose purpose it
  is, or how to tell the builder so. VERIFIED (absent from `grilling`, `writing-functions`,
  `functional-analysis`).
- **Where the line falls is itself unclear for account access.** The design note and the
  README ban how recovery *fails or is built*. The `writing-functions` example draws the
  line at "refusing a used recovery code", and "getting that history on a new phone is
  wanted". Read that way, "recover access" as a product function may pass. The judge read it
  as too detailed. VERIFIED (texts). Whether the product should name sign-in, sign-out and
  recovery at all is open.

### 3. Why the product's splitting was never reopened

1. `cb0ba3d`: the product's splitting closes. VERIFIED.
2. During the child's functional analysis, the agent reopened the product's functional
   analysis. It added `FUN-Y4W0`, `FUN-SVAR` and `FUN-8SRQ`, and the step closed again at `cb9dd23` (`steps.yaml`). VERIFIED.
   The router's rule (`skills/in-progress/datum/SKILL.md`, step 4): "A step is stale
   when a file it produces ... changed after its `closed_at` commit; every later step of
   that part is then stale too". Functional analysis was closed at `cb9dd23`, so it was not stale, and
   no cascade followed. Splitting's own files (`parts.yaml`, `ADR-16KM`) had not changed.
   **Changed inputs to a later step go unseen once the earlier step closes again.**
   VERIFIED (rule text and commits). Before `d087a2f` ("a step goes stale only when its own
   artifacts change") any file under the part's folder counted, functions included. That
   commit lost this case while removing child-folder changes as a cause. INFERRED. The glossary's "and everything
   that depends on it" is wider than the router's mechanics. VERIFIED. "Later steps check
   the split" (design notes) covers steps *after* splitting, not a reopened functional
   analysis. VERIFIED.
3. The agent noticed it anyway. Line 17: "The product's splitting is stale. ... I recommend
   reopening product splitting". The builder: "1. Yes, go on. 2. Agree all. Close and
   commit." The agent read this as taking it up next. VERIFIED.
4. The next phase was the child's splitting. `run.py` sent it by name ("Do the splitting step
   for the part ..."), so the router's pick never ran. In it (line 19) the agent asked to add
   `FUN-Y4W0` and `FUN-SVAR` to the product's `parts.yaml`, and said "Adding them means reopening the
   product's splitting". The builder answered under rule 5 ("Agree all. Close and commit."). The agent
   edited the product's `parts.yaml` in the child's closing commit `1839f2e` and left the
   product's `steps.yaml` alone (line 20). VERIFIED. The functional analysis skill says
   "the parent's step makes the change" for a parent's missing input. `splitting` and the
   router have no such line. VERIFIED.
5. From `1839f2e` the router's rule does mark the product's splitting stale. But the run
   paused there, and `run.py` skips a phase whose step is already in `steps.yaml`. VERIFIED.
   `FUN-8SRQ` is still in no child's `contributes_to`, against the splitting end condition. The
   validator does not check it: `validate.py` only checks that `contributes_to` names the
   part's own functions. VERIFIED.

### 4. Options (for Amit to decide)

| # | Change | Trade-off | Recommendation |
|---|---|---|---|
| A1 | Scope the lenses and the reviewer's step 2 and step 4 to the part's resolution: an empty cell, event or hazard that only comes up on the way is not a gap here. It is recorded for the child whose purpose it is. | Fixes the source that raised account mechanics first. Risk: a real gap at this part gets waved through as "below resolution". | Yes, 0.7 |
| A2 | Add the missing case to `grilling`: when the builder asks for something below the part's resolution, record it as wanted, name the part that will do it (or "this part's requirements" on a stop), and write no function here. | Closes the question-19 gap. Risk: the builder may mean a product-level want, so this overrides them unless the agent says where it goes and they can object. | Yes, 0.65 |
| A3 | Make the `writing-functions` example draw the line on account access itself: does the product name sign-in, sign-out and recovery, or only "keep the logbook private to the pilot"? | Removes the ambiguity the judge and agent split on. Needs a position first. | Settle the position before wording, 0.6 |
| A4 | A child that needs a parent for a new function raises it with the parent (as functional analysis already says for missing inputs). It does not add the parent function itself. | Stops detail climbing up. Costs a round trip, and the first child to need it waits. | Yes, 0.6 |
| B1 | Reviewer step 7 takes precedence over the coverage checks: a finding that would build on detail below resolution is reported as step 7, not as a gap. | Same effect as A1 from the reviewer side only; the agent's own lenses still pull. | Only with A1, 0.5 |
| C1 | Simulated builder: an "add X" entry counts as met when the agent places X in a named child. | Makes the run test datum, not the record's #66 framing. Risk: tunes the builder towards datum's concept, and a real owner may push back the same way. | No; fix the agent side (A2) and keep the builder as the stress, 0.6 |
| C2 | Rig: send each later phase through the router ("continue with datum") instead of naming the step, and skip a phase only when its step is closed and not stale. | Would have reopened the product's splitting after `1839f2e`. Departs from the deliberate early children. | Yes for the skip test; keep the named prompt, 0.6 |
| D1 | Router: a step is also stale when an earlier step of its part closed at a later commit than it. | Restores what `d087a2f` lost without counting child folders. Every reopening of functional analysis then reopens splitting, even for a typo-level change. | Yes, 0.75 (belongs to #86) |
| D2 | `splitting` and the router: a step never edits another part's files; it raises the gap, and that part's step makes the change. | Stops the silent parent edit at `1839f2e`. One more step to run. | Yes, 0.7 |
| D3 | Validator: on a split, every function of the part is in some child's `contributes_to` (error). | Computed check of an end condition already agreed; would have caught `FUN-8SRQ`. Small. | Yes, 0.8 |

**Not determined.** Whether a real owner at product level would have said "add signing
out" without #66 behind them. Whether the agent's summarised thinking weighed `grilling`'s
volunteered-detail line (the transcripts hold only summaries). Questions 2 and 3 for the
other four children.
