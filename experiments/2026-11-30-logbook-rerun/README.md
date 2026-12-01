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

Not run yet.
