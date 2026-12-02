---
name: datum
description: Use when starting, resuming or steering work on a product built with datum (a .datum/model/ folder of functions, requirements and parts), when the builder describes something new to build, when it is unclear which step comes next, or when it must be judged whether something is done or ready. Reads the state on disk and loads the next engine step. Not for a question about datum itself, an edit that changes no meaning, or how the builder likes to work.
---

# datum: where are we, and what comes next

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

## The model on disk

- Everything is under `.datum/model/`. Every part has an entry, with its `PRT-` ID, in
  its parent's `parts.yaml`, and its own folder below its parent's. The top part, the
  product, is the one entry of `.datum/model/parts.yaml`; its folder is
  `.datum/model/product/`.
- A part holds `parts.yaml` (its children), `functions/`, `requirements/`, `proofs/`,
  `interfaces/`, `externals/`, `decisions/` and `analysis/` (elicitation records
  `ELI-`, scenarios `SCN-`, losses `LOS-`, hazards `HAZ-`, spike results `SPK-`,
  research `RES-`), one YAML file per artifact, named by its ID.
- Any step that names an outside thing (a user, the host, an outside service or API, a
  shared resource) not yet in the model writes its `EXT-` file in its part's
  `externals/`.
- An ID is a type prefix and 4 Crockford base32 characters (`REQ-7K3Q`). Links name IDs,
  never paths.
- `.datum/model/<part>/steps.yaml` records the engine steps the builder has closed, e.g.
  `functional-analysis: {closed_at: "<commit>"}`; splitting is recorded as
  `splitting: {closed_at: "<commit>", decision: ADR-…}`.
- States a person decides: `draft`, `agreed`, `retired`. Everything else is computed.
- An increment's scope (function IDs, and deferrals with their reasons) is in the
  description of its GitHub milestone. Open questions and work are GitHub issues; they
  never mirror model state.

## What to do

1. **Act directly, loading no step, only for:** a question about datum itself or its
   terms (what EARS means), an edit that changes no meaning (a typo, a broken link
   target), or how the builder likes to work with you. Anything about the product,
   including a question ("is this all right?", "would this work?"), goes through a step,
   because the answer depends on the model's state and the step's techniques.
2. **First contact.** If the project's `CLAUDE.md` (or `AGENTS.md`) lacks the line
   "This project is built with datum. Load the `datum` skill before answering any
   question about this product or doing any work in it.", offer to add it; without it,
   later sessions skip datum. If `uv --version` fails, datum's scripts cannot run: tell
   the builder to install uv (https://docs.astral.sh/uv/) before going on.
3. **No `.datum/model/` folder** and the builder describes something to build: load the step
   `functional-analysis` for the product.
4. **Otherwise find the work.** For every part, read `steps.yaml` and compute what is
   open or stale:
   - A step is open when it is not in `steps.yaml`.
   - A step is stale when a file it produces (the map below) changed after its `closed_at`
     commit (`git diff --name-only <closed_at> -- .datum/model/<part>/`); every later step of that
     part is then stale too, and so is every part whose files link to a changed ID.
   - A step is also stale when a file an earlier step of its part produces changed after
     the step's own `closed_at`. Closing the earlier step again does not clear it.
   - Pick the highest stale or open part (closest to `.datum/model/product/`), at its earliest
     such step, in the order below the map.
5. **If the request clearly belongs elsewhere,** say so and go there: a new capability
   reopens the product's functional analysis; a value a part cannot meet goes up
   to the parent as an issue (problems go up, changes do not).
6. **When considering whether something is done or ready,** decide it here, not inside one step:
   list every step the thing feeds, read each one's end condition from its skill, and
   check each against the model. Report what holds, what does not, and what you did
   not check.
7. **Load the step's skill** with the Skill tool (`datum:<step>`) and follow it. Tell the
   builder in one line which part and step you are in, and why.

## The map

| # | Step | Runs | Produces | Reviewer |
|---|---|---|---|---|
| 1 | `functional-analysis` | every part | functions, externals, scenarios, losses and hazards | `review-functional-analysis` |
| 2 | `splitting` | every part | the part's children in `parts.yaml`, and the decision to split or stop | `review-splitting` |
| 3 | `requirements` | every part | requirements and their proofs | `review-requirements` |
| 4 | `synthesis` | every part | decisions with trade studies, units, interfaces with their callable form, externals, derived requirements, the deployment view | `review-synthesis` |
| – | `increment` | once per increment, after the product's synthesis | the scope: functions plus deferrals | – |
| 5 | `design-evaluation` | once over the tree in scope | an early run of the parent proofs against the design; problems across parts | `review-design-evaluation` |
| 6 | `cases` | every part in scope | executable cases for the part's proofs | `review-cases` |
| – | `build` | each leaf part in scope | code that passes the locked cases | `review-build` |
| – | `verify` | once per increment | evidence at one commit; the release | – |

Order: steps 1–4 run in every part, the product first. After the product's synthesis
and before any child starts, `increment` sets the scope by function; a part outside it
does not run and keeps only its purpose and its interfaces. Each part in scope then
runs steps 1–4, until a part meets the stop rule. When every part in scope has closed
synthesis, one `design-evaluation` covers the tree in scope, then `cases` (different
parts' cases may be written in parallel; a part's cases are ready before its code), then
`build` and `verify`, from the leaves up. No leaf is built before the evaluation.

Each step loads its own techniques; a technique's conditions may depend on the part
(scenarios are forced for the product). Steps 1–6 and `build` end in a review loop with
their reviewer agent; `increment` and `verify` close on computed checks.
The builder closes every step; you never write `steps.yaml` without their word.
