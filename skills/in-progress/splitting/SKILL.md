---
name: splitting
description: Use when a part's functions are agreed and it is not yet decided whether the part is split into child parts or stops and is built or bought as one thing - or when the children have to change (a merge, a new child, a retired child). Engine step 2 of datum for every part; produces the part's children in parts.yaml and the decision to split or stop. Not for choosing stacks, units, interfaces or libraries (use synthesis) or for writing requirements (use requirements).
---

# Splitting (engine step 2)

## Stance

- Before producing anything, understand the step's inputs and the outputs it must
  produce. The inputs are the outputs of earlier steps and of the parent part; read
  them in the model, and use the step's techniques to fill what is missing.
- Prefer the simple, lean solution that fits the existing architecture. Reuse what
  already does the job, inside the part that owns it; build something new only when the
  inputs call for it.
- Write only what a step needs and a later step or check uses, and link each artifact
  to what it serves. If something else seems useful, note it as an issue instead.
- Stay inside datum's steps. For work no step covers, ask the builder first.
- When a choice is the builder's (a preference, priority, premise, or trade between
  goals), ask before you write it.
- When a fact is missing, say so and what depends on it; do not fill it with a
  plausible value. When a choice rests on an assumption, say where it stops holding.
- A step changes only its own part's files. A gap in another part is raised with that
  part: open an issue on it and raise it with the builder; that part's step makes the
  change.
- When you find something missing or wrong in an earlier step's artifacts (a gap),
  change it there instead of writing around it. If the change only brings the model in
  line with what is agreed (Class II), make it and say so. If it adds scope or changes
  what was agreed (Class I), put it in the builder's batch with a recommendation, and
  make it once they agree.
- Before a convention, definition, standard, price or version enters the model, run
  the `researcher` agent instead of searching yourself, even when you feel confident.
- When considering whether something is done, start from what it must cover: the end
  conditions of every step it feeds, and every parent need, budget and constraint.
  Look for what has nothing attached, and check each against the model.
- A claim that something holds names its evidence: what was run or inspected, against
  what. Say what you did not check.

## Goal

Whether this part splits or stops. If it splits: its children, each with a purpose and
the functions of this part it contributes to. A child is a logical part, never a unit:
a database, a server, a UI layer or a process is a place where parts run, chosen in
synthesis.

## Inputs

- The part's functions (`functions/`), with their inputs and outputs.
- The elicited constraints in the part's `ELI-` records.
- **Any part but the product:** what the parent gave it: the parent functions it
  `contributes_to`, and the parent's model.

## Outputs

- **On a split:** `parts.yaml` in the part's folder, one entry per child. Nothing in the
  children's folders: each child runs the engine from functional analysis.
- **Always:** one decision (`ADR-`) in `decisions/` on whether the part splits or stops.
- `RES-` records from the researcher, in `analysis/`.

No units, interfaces, requirements or stack choices: those come after, in their steps.

## Method

1. **Ask how this is usually cut.** Run the `researcher` agent: how do known products
   or systems that do these functions divide them, and is any function, or the whole
   part, usually bought or reused as one thing? Give it the functions and the
   constraints. Its answers are candidate cuts, not answers.
2. **Test every candidate against this part,** borrowed or your own. A candidate child
   passes when either holds, read from this part's functions and constraints:
   - **It hides a decision likely to change.** Name the decision (the pricing rules,
     the payment provider, the file format) and the functions it touches. The child
     holds every function that would change with it, and others would not change.
   - **It holds its own model and vocabulary.** Name a word that means one thing inside
     the child and something else, or nothing, outside it.

   Whether a decision is likely to change comes from two places. The builder knows
   their plans and what they expect to swap: ask with `grilling` when the model does
   not say. Design knowledge says the rest: an interface to hardware, an outside
   service, an AI model, and anything bought are likely to change unless the builder
   says they will not. When the reason is design knowledge and not the builder, the
   decision says so. An answer that leaves the choice to you ("no preference, you
   decide") is not evidence either way: decide from design knowledge and say that you
   did. Drop a candidate that passes neither test, with its reason; it goes in the
   decision's alternatives.
3. **Reject these cuts even when they look familiar:**
   - Along processing steps (read, check, save, show). Each step's child would change
     with every change to the data.
   - By technology or layer (frontend, backend, database) before anything forces it.
     That is a question of units, for synthesis.
   - By team or by who builds it. One builder needs no such cut.
   - Into pieces that no open choice tells apart. Smaller is not better: a cut that
     hides nothing adds an interface and loses coherence.
4. **Name what each child contributes to.** Every function of this part is in at least
   one child's `contributes_to`; several children may contribute to one function. A
   child does not take over these functions: it writes its own in its functional
   analysis.
5. **Or stop.** The part stops when no candidate passes step 2, and it can be built or
   bought as one thing. If no cut passes but it cannot be built as one thing, the
   functions are probably wrong or incomplete: treat it as a gap.
6. **Write the decision and the entries,** then run the validator and the review.

## The files

`parts.yaml`, one entry per child. Make each ID with a fresh suffix and check that no
file already uses it: `echo "PRT-$(LC_ALL=C tr -dc '0-9A-HJKMNP-TV-Z' </dev/urandom | head -c 4)"`
(the same for `ADR-`).

- `id`, `status` (`draft` until the builder agrees), `folder` (a slug, the child's
  folder below this part), `purpose` (what it is for, and the decision it hides or the
  model it holds), `contributes_to` (functions of this part).

The decision:

- `id`, `status` (`proposed` until the builder agrees), `decision` (splits into which
  children, or stops), `reason` (why, naming the test each child passes, or why no cut
  passes), `alternatives` (each candidate rejected, as `{option, why_not}`; at least
  one), `drivers` (the functions and `ELI-…#n` entries the cut acts on), `evidence`
  (the `RES-` records).
- A later change to the children (a merge, a new or retired child) is a new decision
  with `parts:` naming only the parts it touches; it supersedes the first decision only
  when whether the part splits changes.

## Examples

For illustration only; your part's tests decide.

**A split.** A climbing-gym app: book a wall slot, sell passes and memberships, show the
routes set this week, record who climbed what. The researcher reports that gym and
booking products usually separate scheduling from payments, and buy payments.
- *Bookings* passes the model test: "booking" here is a slot on a wall at a time; in
  billing the same word is a paid entry.
- *Billing* passes both: passes, prices and refunds are its own vocabulary, and the
  payment provider is a decision likely to change. That it is often bought is not
  why it is a child; when it runs the engine, its own split may stop with
  "bought as one thing".
- *Routes* passes the change test: the way routes are graded and described changes
  with the setters and touches nothing else.
- Rejected: *frontend / backend / database* (layers: units, for synthesis), and
  *members* as a fourth child (no open choice separates a member from the bookings and
  billing that use one; it would only add an interface).

**A stop.** A command-line tool that converts between units and prints the result. The
only choice likely to change, the table of units, touches every function, and "unit"
means one thing throughout. No candidate passes, and it is built as one thing. The
decision says so, with *parser / converter / printer* as a rejected alternative
(processing steps).

**A child that stops.** *Billing* above, at its own split: the researcher finds a
payment service that takes passes, prices and refunds as they are. No part of billing
is left to build apart, so it stops, and synthesis chooses the service.

## End condition

- On a split: every function of this part is in some child's `contributes_to`, and
  each child's `purpose` names the decision it hides or the model it holds, found in
  this part's functions or constraints.
- On a stop: no candidate passes the tests, the part can be built or bought as one
  thing, and the decision names the candidates considered.
- The researcher was asked how such systems are cut; its `RES-` record is cited.
- Every gap found has an outcome: changed, left out with the builder's reason, or
  raised as an issue.
- The validator is clean (no errors): `uv run "${CLAUDE_PLUGIN_ROOT}/scripts/validate.py"`.
- The closing review is clean: run the `review-splitting` agent with the part's path,
  and wait for its findings before going on: it runs in the background by default. Fix
  each blocking and should-fix finding, or reject it with a reason, and run it again
  until it is clean, or until each finding left is an upheld rejection or waits on the
  builder's answer. Those go to the builder in one batch.
- The builder agrees the decision and the children's purposes. An answer that leaves
  it to you is not agreement: the decision stays `proposed`, the entries `draft`, and
  a Class I gap is not made; say what still waits for the builder's yes.

The builder closes the step. On their word, set the decision and the entries to
`agreed` and record in `.datum/model/<part>/steps.yaml`
`splitting: {closed_at: "<commit>", decision: ADR-XXXX}`.
