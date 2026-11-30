# Splitting at scale (2026-11-30)

**Question.** Does the `splitting` step skill (#78) handle a large real project, and a
child part in a recursion? Two parts of it: (1) on a large real product, does a run find
cuts that look sensible, grounded in the part's own functions and constraints; (2) on a
child part, with its parent's purpose and what was said higher up, does a run split or
stop sensibly, and does it keep to the child's own functions?

Follows `../2026-11-29-splitting-test/` (small invented products, three runs each). That
rig is copied here with changes (below); its folder is not touched.

## Method

- **Samples (two).** `pendentive`: the top part of a large real project. One invented
  large child part: a part below a top part, with the top part's model and parent entry
  beside it. Each sample is in `samples/<name>/.datum/`; `samples/<name>/part.txt` holds
  the tested part's folder relative to the sample root (default
  `.datum/model/product`, a child e.g. `.datum/model/product/ticketing`).
- **Runs.** One run per sample (`--repeats` to change), a fresh agent (`claude -p`, new
  session) on Sonnet, with the datum plugin built from this repository. The prompt names
  the part: "Do the splitting step for the product." for the top part; for a child,
  "Do the splitting step for the part <name>, at <path>." (the skill takes the part's
  path, so the path is given).
- **Where, tools, simulated builder:** as in the 2026-11-29 rig. The builder's record is
  the elicitation records of the part and of every ancestor part, each under a heading
  naming its part.
- **The judge.** A fresh Sonnet call (`judge.md`) given the part's functions, the
  elicitation records of the part and its ancestors, the parent's `parts.yaml` entry for
  the part (its purpose, for a child), the run's `parts.yaml` and decision, and the run's
  final `analysis/ELI-*`, `analysis/RES-*` and the functions it added or changed, each
  marked NEW or CHANGED. It is told hazards are not a splitting input. Qualitative:
  prose and a short verdict per child.
- **Reference.** A note in `reference/` (written apart from the runs) says what a good
  cut of each sample looks like. It is compared with each run by hand; nothing is
  scored.
- **Measured** (check.py, from the tested part's folder): split or stop, grouping of
  functions into children, coverage, functions changed, validator errors and warnings,
  cost and builder replies. With one run a sample there is no reproducibility measure.

## Changes from the 2026-11-29 rig

| File | Change |
|---|---|
| `setup.py` | `part_of(sample)` reads `part.txt`; the model is looked for, the closing commit set and `part` recorded in `run.json` at that folder; `--repeats` defaults to 1; work folder `~/.cache/datum-experiments/2026-11-30-splitting-scale/` (`$DATUM_TEST_WORK` still overrides) |
| `run.py` | prompt per part; the builder's record has the part's and every ancestor's elicitation records |
| `check.py` | measures, groups, decisions and functions from the tested part's folder; judge gets ancestors' records, the parent's entry and the run's additions; the scrub is kept |
| `builder.md` | one line: the record may hold earlier sections about higher parts |
| `judge.md` | the new inputs; one line that hazards are not a splitting input (safety gaps are functional-analysis gaps, not missed children). This fixes a weakness of the last judge: it saw only the original sample, so it could not check records, research or functions the run added |

## How to run

All scripts run with `uv run`, from this folder.

1. `uv run setup.py` (`--samples a,b` to narrow). One run folder per sample.
2. `uv run run.py --all`. A failed run is replaced with
   `uv run setup.py --samples <name> --repeats 1`, then run.
3. `uv run check.py --judge`: collect, measure, judge. Output in `results/`.
4. Read `results/` for anything personal before committing, read each summary and compare
   it with `reference/` by hand.

## Result

Run 2026-11-30, one run per sample, on the skill before the fixes of `6d31eac`. Numbers:
`results/table.md`; decisions and the judge's readings: `results/summaries/`; compared by
hand with `reference/`.

**Transit child (`service-operations`, 38 functions, a recursed split).** 5 children
(vehicle-tracking, arrival-prediction, service-control, driver-duties, run-record)
against a reference of 7. It merged disruption management with the control room
(defensible) and folded the live feed into tracking (weaker: the judge saw the feed as a
pipeline tail). Recursion works on a child: the run kept to the child's own functions.
Cost $6.20, 2 replies.

**Pendentive top part (17 functions).** 8 children: conversation, source-intake,
life-state, agent-development, agent-runtime, work, acts, operation. 7 of Pendentive's 11
systems come back nearly one to one, though the sample names none of them. Hosting was
dropped, which is correct per the audit: it is a unit, not a part. Authorization and
Actuation merged into `acts`, and External Access dissolved into source-intake, acts and operation.
Those are two of the trust boundaries the audit called right. Decided
2026-11-30: no trust-boundary split criterion; recorded in `docs/design-notes.md` (Parts,
split criteria) with its known weakness. Cost $8.48, 4 replies.

**The judge.** It marked conversation and agent-runtime ungrounded because their "likely
to change" came from design knowledge. The rule was then changed (`6d31eac`) to accept
that.

**Functions changed.** Both runs added and changed functions (Pendentive 4 added, 11
changed; transit 4 added, 9 changed), before the fix to Class I gaps.

**Limits.** One run each, before the fixes; reproducibility is not measured.

