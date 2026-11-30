# Splitting test (2026-11-29)

**Question.** Does the `splitting` step skill (#78) produce reproducible cuts: the same
split or stop, and the same grouping of functions into children, when fresh agents run
it on the same part? And do the cuts look sensible: each child's purpose names a
decision or model found in the part's own functions or constraints, no cut by unit,
layer, processing step or team, and known-good cuts (bought pieces included) emerge
without a proven or novel label? Issue #83.

**What it is not.** There are no reference cuts (the project owner, 2026-11-29): quality
is read, not scored against an answer. Three runs a sample find whether the cut varies;
they cannot show a rate.

**State (2026-11-30):** run on three of the seven samples; see Result.

## The samples

Each sample is a product's model as the splitting step would find it, in
`samples/<name>/.datum/model/product/`: functions (`functions/FUN-*.yaml`, with inputs
and outputs, `schemas/function.yaml`), an elicitation record with constraints
(`analysis/ELI-*.yaml`), and `steps.yaml` with `functional-analysis: {closed_at: …}`.
No scenarios, losses or hazards, since splitting does not read them (`docs/design-notes.md`,
Parts, splitting and the level of detail). The pilot showed a run reads their absence
as a gap (see Pilot).

| Sample | Meant to probe |
|---|---|
| photo-renamer, holiday-planner, bakery-orders, greenhouse, contest-logger, freelancer-invoicing, community-clinic | written by the main session, checked by the owner; each one's probe goes here before the run (large to small, a hardware interface, less familiar parts, one that should stop, a layer trap, one where the change test and the model test disagree) |
| pilot-chore-rota | rig pilot only, never measured: a four-person flat's chore rota with a text-message channel the owner expects to change (ELI-SG0A#3) |

Samples stay out of the skill's examples and away from the logbook and the deduper
(#83). A sample must hold what any answer it expects rests on (lesson 11): a decision
said to be likely to change is said so in its elicitation record, since the builder can
only confirm what the record says.

## Method

- **Runs.** Each sample 3 times, each a fresh agent (`claude -p`, new session) on Sonnet
  (`--model sonnet`), with the datum plugin built from this repository (`skills/in-progress`,
  `agents/`, `scripts/`, `schemas/`) as a builder would have it. The prompt is the same
  for every run: "Do the splitting step for the product." The product is the only part,
  so the prompt has one reading (lesson 12).
- **Where.** Run folders live outside the repository (lesson 18), each a git repository
  holding the sample's model, the one-line `CLAUDE.md` that makes datum load (lesson 1),
  and functional analysis closed at the fixture commit. Commits made in a run carry a
  neutral identity.
- **Tools.** The agent sees every tool. Skills, reading, searching, writing, agents,
  `WebSearch`, `WebFetch` and sandboxed shell commands are approved; any other call is
  refused when made (`dontAsk`), as in the 2026-11-14 retest (lesson 14). The web tools
  are approved because the skill's first move is the `researcher` asking how such
  systems are cut.
- **The simulated builder.** After each turn the agent's final message goes to a
  tool-less Sonnet call with the fixed rules in `builder.md` and the sample's
  elicitation record. It answers from the record only, naming the entry, and answers
  "No preference, you decide." to everything else, agreement and plans included. If the
  message puts nothing to the builder, the run ends; otherwise the reply resumes the
  same session. At most 6 replies (lesson 20: a one-turn run would penalise asking).
- **The judge.** A fresh Sonnet call (`judge.md`) given the sample's functions and
  elicitation record and one run's `parts.yaml` and decision, never another run. It
  reads each child, or the stop, qualitatively: is the purpose grounded in a decision or
  model found in the sample, is it a unit, layer, processing step or team cut, does the
  cut look sensible and where does it look odd. Prose plus a short verdict per child; no
  score.

## What is measured

From the files each run left (lesson 19: agents write through Bash heredocs, so the
files, not the tool calls, are read):

| Measure | How |
|---|---|
| Split or stop | split when `parts.yaml` has a child not retired; stop when there is a decision and no child; none when no decision was written |
| Same outcome across the 3 runs | per sample |
| Same grouping across the 3 runs | Functions are grouped together when they contribute through exactly the same children (a stop puts all in one group; a function no child names is "uncovered"). For two runs, pair agreement is the share of function pairs on which they agree, together in both or apart in both; "identical" means the groupings are the same. Per sample: the mean and lowest over the 3 run pairs, and how many pairs are identical. Child names do not matter |
| Coverage | functions in no child's `contributes_to` |
| Functions changed | functions the run added or removed (a gap it fixed) |
| Validator clean | `validate.py` from the run's plugin: errors and warnings |
| Judge's reading | per child, in `results/summaries/<sample>.md` |
| Side by side | `results/summaries/<sample>.md`: the 3 runs' outcome, children, purposes, `contributes_to`, decision, reason, rejected cuts and the judge's reading, for a person to read |

Cost and the number of builder replies are recorded per run.

## Rig

| File | Does |
|---|---|
| `setup.py` | builds the plugin and one run folder per sample and repeat under `~/.cache/datum-experiments/2026-11-29-splitting-test/` (or `$DATUM_TEST_WORK`); copies only `samples/<name>/.datum/`; prints how to launch |
| `run.py` | drives runs: the agent's turns and the simulated builder; logs each turn's stream-json, each exchange and the outcome beside the run's `product/` folder |
| `builder.md` | the simulated builder's fixed rules |
| `judge.md` | the judge's prompt |
| `check.py` | collects finished runs into `results/runs/` (transcripts into `results/transcripts/`, kept out of git), scrubbed with `scrub_text` from the fixed `../2026-11-28-manual-run/collect.py`; then measures from `results/` only and writes `results/table.md`, `results/check.json` and `results/summaries/` |

## How to run

All scripts run with `uv run`.

1. The owner checks the samples. Then, once, for all samples together (setup rebuilds the
   plugin each time it runs, so runs made apart may get different plugins):
   `uv run setup.py` (3 runs of every sample; `--samples a,b` to narrow).
2. `uv run run.py --all`: every run not yet done, one after another. A run that fails (a
   usage limit, an API error) ends with status `failed` and is not measured; make a
   replacement with `uv run setup.py --samples <name> --repeats 1` and run it.
3. `uv run check.py --judge`: collect, measure, judge. Rerunning it judges only runs not
   yet judged.
4. Read `results/` for anything personal before committing, and read every summary by
   hand before writing the result (lesson 13).

## Pilot (2026-11-29)

One Sonnet run on `pilot-chore-rota`, datum `918c534`, to find rig faults (lesson 22).
Outputs in `pilot/` (made with `check.py --results pilot --judge`; transcripts kept
out of git). The pilot is not part of the result.

**What worked.** VERIFIED from the run's stream-json and subagent metadata. The plugin
loaded; the run went `datum` > `splitting` > `researcher` > `grilling` >
`review-splitting` (four rounds), every agent on Sonnet. No permission was refused. It
asked the builder real questions; the builder answered from the record with entry IDs
and "No preference, you decide." for the rest. The run split into *rota* (model test,
"turn") and *messaging* (change test, the channel in ELI-SG0A#3), validator clean, and
recorded the builder's "you decide" answers as a new elicitation record. check.py
collected it, the grouping measure handled functions shared by both children, and the
judge read both children as grounded and not a wrong kind of cut.

**Rig faults found, and fixed:**

1. **The run left the step.** Lacking scenarios, losses and hazards, it recommended
   reopening functional analysis; the builder's "you decide" let it go there, and it
   started (stopped by hand, about $2.26 spent by then; status recorded as stopped by
   hand). Fixed in `builder.md`: a proposal to start, reopen or go on to other work is
   answered "Not now.", and the exchange ends when all that is put to the builder is
   approval of the finished proposal or going on. Replayed on the pilot's two messages:
   round 0 now answers the reopening "Not now.", round 1 ends the run. VERIFIED.
2. **The git user's name reached the transcripts** through Claude Code's git status in
   the system prompt. Fixed: setup.py sets a neutral `user.name` and `user.email` in
   each run's repository, and check.py also scrubs the global git name and email.
3. **"Functions changed" compared IDs only,** so the four functions the run edited did
   not show. Fixed: check.py compares each function file with the sample's.
4. **The samples' `steps.yaml` is in block style,** which setup.py's first pattern did
   not match. Fixed, and tested on both styles.
5. Small: the uncommitted-changes warning fired on this experiment's own files (now only
   the plugin's folders); launch lines did not carry `DATUM_TEST_WORK`; a pilot sample
   would have run with the real ones (now `pilot-*` runs only when named).

**Not fixed, for the owner:**

- **The samples have no scenarios, losses or hazards.** The run read that as a gap in
  functional analysis and spent a question and a review round on it. Rule 4 of the
  builder now keeps it from going there, but a run may still leave the cut open on it.
  This is lesson 11 (the fixture must match the premise).
- **The researcher's page downloads were refused** (the Bash sandbox has no network), so
  research relied on WebFetch summaries. The same for every run.
- **Subagents ran in the foreground** under `claude -p`, so the skill's "it runs in the
  background by default" clause is not tested here.
- **The run edited agreed functions** (inputs for last week's assignments, contact
  details, done reports by reply) after "you decide" answers, so "functions changed"
  will be part of what varies between runs.

## Result

Run 2026-11-29 and 2026-11-30. Numbers: `results/table.md`; the runs' decisions and the
judge's readings: `results/summaries/`. Read by hand (lesson 13).

**What was run.** Only 3 of the 7 samples (bakery-orders three times, greenhouse,
community-clinic), agreed with the project owner to save usage. The other runs failed on
the usage limit and are not measured (`failed` in `results/table.md`). Reproducibility is
answered for one sample only.

**First round** (skill at `543d7b2` or earlier).

- **bakery-orders, 3 runs:** all split the same way: catalogue, orders, delivery slots,
  payments. Pair agreement 0.99. Reproducible.
- **greenhouse-r1-7ea7e4 stopped.** Four answers of "No preference, you decide" about
  what will change were read as "nothing will change", so sensors, motors and phone
  alerts stayed in one part. A fault in the skill.
- **community-clinic-r2-7c1861:** split in five (patient-records, scheduling, reminders,
  phone-assistant, claims), judged sensible. But it recorded the decision `agreed` on a
  "no preference" answer, and made Class I gaps (11 functions changed) without a real yes.

**Fixes** (`6d31eac`; the judge prompt changed the same way).

- "Likely to change" also comes from design knowledge: hardware interfaces, outside
  services, AI models and bought pieces count unless the builder says otherwise, and the
  decision says which source it used.
- "No preference" is neither evidence nor agreement.

**Rerun on the fixed skill.**

- **greenhouse-r1-6ec470:** splits into sensing, equipment, control and alerting. Judge:
  broadly sensible; weak placement of the views and the alert limits.
- **community-clinic-r1-58a3ed:** the same five-way cut (pair agreement 0.97 with r2);
  decision `proposed`, entries `draft`, 1 function changed instead of 11.

**Cost** per run: bakery $2.74, $3.86 and $10.84; clinic $6.52 before the fix and $3.86
after; greenhouse $1.80 (the stop) and $5.38 (the split).

**Other findings.**

- Splitting adding functions is agreed behaviour (gaps; design notes, "Going back"). The
  fault was doing Class I gaps without a yes.
- Decisions are long (10 to 11 rejected alternatives): issue #84, parked.
- The judge could not see records a run added, so it marked some citations as absent. Fixed
  in the `2026-11-30-splitting-scale` rig, not in this one.

**Limits.** Three of seven samples, one to three runs each. The runs before and after the
fix are different runs, not a paired comparison. No rate is measured.
