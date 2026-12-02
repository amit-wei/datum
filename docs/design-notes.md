# Design notes

Working record of the design grilling for this library. Positions here are **not
final**; each carries its state. Research summaries are in `research/`.

Started 2026-10-14.

## Thesis

Systems engineering was skipped in software because it was slow. With AI implementers
it becomes the enabler of speed: if every requirement is justified, verified by a test,
and allocated to a coherent architecture, implementation is well-chunked work that AI
can do fast with little oversight. Human review moves upstream, from code to the model.

**Slop** is code patched together from desired features with no cohesive spine.

**The failure mode to avoid** is the opposite: Pendentive, after about a month, held about 620 system
requirements, 177 interface rows, 198 decisions, 117 open questions, and no code.

## Positions

| # | Position | State |
|---|---|---|
| P1 | Audience: its author first; later solo devs; later small teams | agreed |
| P2 | Claude Code first; the method in portable formats (Agent Skills, AGENTS.md, plain files); hooks and subagents as a Claude-specific enforcement layer | agreed |
| P3 | Stack-agnostic. Stack, toolchain and conventions are an **output** of the workflow (a synthesis decision), not an input. The input is "what do you want to do" | agreed |
| P4 | The model may contain what the code does not have yet, if its state says so. Model and code agree for built items | agreed in concept |
| P5 | Independent verification: tests derived from requirements before implementation; the implementer cannot weaken them | agreed in concept |
| P6 | Each level runs the full SE engine, **including synthesis** (architecture), before the next level is derived | agreed |
| P7 | A layer is completed for its scope. The product layer's scope is the whole product; deeper layers are scoped to the current increment | leaning; needs practice to raise confidence |
| P8 | Requirements and architecture co-evolve within a level (Twin Peaks). No architecture in requirement text; architecture lives in decisions and the architecture description | leaning |
| P9 | The meta-model (artifact types, links, states, validator) is the spine of the library; skills are operations on it. Evidence: supported with conditions, but **not built first in full** — grow it with the first skill and real project; every type and link needs a named consumer (`research/2026-10-metamodel-evidence.md`) | leaning |
| P10 | One canonical workflow first; custom composition after it is proven on a real project | agreed |
| P11 | Autonomy deferred; gates are explicit so they can be loosened later | leaning |
| P12 | Architecture has two views: logical (parts, interfaces) and deployment (units that run separately, each listing the parts it hosts). One unit by default; every extra unit needs a decision that cites the requirement forcing the boundary (`research/2026-10-16-pendentive-audit.md`, L1) | agreed |
| P13 | Each engine step draws on a menu of techniques. Conditions (level among them) make a technique encouraged, forced or banned. Forced only when it must run before something else is written (grilling before anything, scenarios before functions); work due only by closing is left to the end condition, which names the technique (2026-11-09, #25). First entries: end-to-end user scenarios, forced in functional analysis at product level; spikes (see the engine) | agreed in concept |
| P14 | No code for a part until it is analysed down to the stopping rule. Depth only for the increment's parts (P7); nothing modelled below the stopping rule (no file-level components) | agreed |
| P15 | An answer is one rule that holds for every case, or no rule: no carve-outs ("or" branches, exceptions for the top part) | agreed (2026-12-02, #86) |

## The level engine (draft, under discussion)

The same procedure at every level (the recursive SE process of MIL-STD-499B / IEEE 1220).
Corrected 2026-10-14: functional analysis comes before this level's requirements.

**Input to a level:** the requirements and constraints allocated to this part by the
level above. At product level: the needs and the builder's constraints, drawn out by
grilling into an elicitation record (see Skills). Greenfield has no separate intake step.

1. **Functional analysis.** What this part must do to meet its inputs. Infeasible or conflicting inputs go back up (requirements loop).
2. **Requirements.** For each function, requirements that state it is attained and how
   well; plus the constraints flowed down. Each with a verification method and a
   pass/fail criterion (the verifiability gate).
3. **Synthesis.** Choose the parts that perform the functions. Allocate functions and
   requirements to parts, define the interfaces between parts, record each choice as a
   decision with the alternatives considered (the trade study). Choices create
   **derived requirements**, justified by their decision rather than by a parent.
   Its outputs (agreed 2026-10-17): decisions with their trade studies; parts (purpose,
   `contributes_to`, unit); interfaces with their items; ~~budgets flowed down as child
   requirements in each part's folder (a latency or cost budget split between parts);~~
   (superseded 2026-12-01, see Flowdown, design evaluation and cases)
   derived requirements~~, including interface requirements (`of: IFC`)~~ (superseded
   2026-12-02, #86: the ends write those, see Flowdown, design evaluation and cases);
   the deployment view; architectural risks and the requirements that answer them. The part entry is
   the thinnest of these.
4. **Design evaluation** (not "verification", which is the right side of the V). Check
   the synthesis against the requirements: every requirement allocated, key requirements
   walked through the parts as runtime scenarios. A failure changes the architecture or
   renegotiates a requirement (a recorded decision). Loop to 1–3 until it holds.
5. **Cases** (added 2026-10-17). The case author writes the executable cases for this
   level's proofs, as on the left side of the V. The same at every level: a leaf's
   cases test it through the interfaces its parent fixed; a non-leaf's integration
   cases run against stubs until its children exist. See Build and verify.

**Output:** each part with its allocated requirements, the input to its next level.

**The level rule** (agreed 2026-10-17; the usual SE spine, not a new rule; reworded
for parts 2026-11-28, see Parts, splitting and the level of detail below). A choice is
made, a function defined and a requirement tested at the lowest level that holds
everything it touches. A choice that affects more than one part, or a requirement of
this level, is made here; one that affects a single part waits for that part's level.

**Spikes** (agreed in concept, 2026-10-16). A spike is throwaway code that answers a
question: a measurement, a feasibility check. Its result enters the model as evidence;
~~its code is deleted~~ (superseded 2026-11-28: the code is kept, see Spikes under
Skills). It is a technique of the menu (P13), not a free permission: it is
triggered by a named condition in a step, for example research in functional analysis,
or filling a TBD value of a requirement during synthesis. Each spike has ~~a time-box
and~~ (superseded 2026-11-28: a bound and a stopping condition, see Spikes under
Skills) a written question before it starts.

Starting set of triggers (agreed 2026-10-16; revised with use, like everything here):

| Step | Trigger | Output |
|---|---|---|
| 1 Functional analysis | Doubt that a function is feasible | Evidence to keep, change or send it up a level |
| 2 Requirements | A TBD value that can be measured | The value, justified by the spike |
| 3 Synthesis | Trade-study alternatives that cannot be ranked without measuring | Evidence in the decision |
| 4 Design evaluation | A scenario that cannot be walked through the parts on paper | Pass or fail of the walk-through |

**Decomposition and stopping (draft, agreed in principle; superseded 2026-11-28 by
Parts, splitting and the level of detail below):**
- Decompose a part when it has more than one reason to change, when its requirements
  need parts with different technologies or dependency rules, or to isolate a
  high-severity risk.
- Stop when a part carries one function (plus residual functions from scrapped
  items) and is built or bought as one thing; when its requirements can be verified by
  component tests alone; when splitting adds no new interface. (Hardware practice: one
  function, one physical component, bought or made as one. Software: a module built as
  one unit, or a third-party dependency bought as one.)

## Parts, splitting and the level of detail (agreed 2026-11-28, #78)

Why: in the #66 run (`experiments/2026-11-28-manual-run`) a logbook reached 36 functions
and 204 requirements before any split; half were accounts, sync and privacy, and they
fixed the design. Software practice alternates requirements and architecture one part
at a time and keeps the upper part's requirements high level
(`research/2026-11-28-levels-software.md`).

- **There are only parts.** The engine runs per part. "Level" means only where a part
  sits in the tree; nothing depends on it. The level rule reads: a choice is made, a
  function defined and a requirement tested at the lowest part that holds everything
  it touches.
- **Functional analysis gathers what is known about the part** from every source it
  has: what the parent's synthesis gave it, the rest of the model, research, and
  grilling where only the builder knows. Grilling runs at any part that needs it. The
  top part has no parent, so the builder is its only source.
- **A part's functions are all its functions.** Each gets its functional requirements
  and its risk at every part. What differs between parts is the detail a requirement
  goes to, not whether a function has one.
- **The detail is set by where it is proved** (Verification). A requirement is written
  at a part to the detail that a proof and a case at that part verify, and no further;
  what only a child's proof and case can verify is written in the child. The
  questions the builder is asked follow the same line. The skills name no depth scale.
- **Resolution** (agreed 2026-12-01). A part's purpose sets how detailed its analysis
  is; a detailed purpose gets detailed work. It holds what is wanted from the part
  (below the product, what its parent needs from it). What only comes up while the part
  is getting someone that (its steps, variants, failure handling) waits for a child
  whose purpose it is; on a stop it goes to the part's own requirements and design. ~~A
  detail the builder volunteers early is recorded and not built on.~~ (Superseded
  2026-12-02, #87: one rule for every step and check. Detail below the part's
  resolution is recorded and placed with the part whose purpose it is, never built
  here, whoever raises it: a lens, a reviewer, the agent or the builder, volunteered or
  asked for. The agent tells the builder where it went. Written once, in
  `writing-functions`; the other skills refer to it. Why: in the logbook rerun the
  lenses, the reviewer's hazard check and the builder's "add signing out" each pulled
  account mechanics into the product, and only volunteered detail was covered.) Being seen from
  outside is not the test: before a split, everything is. Ours, untested; the logbook
  rerun tests it (account recovery failures must not reach the product's analysis).
- **Later steps check the split** (agreed 2026-12-01). New information can undermine
  split or stop while no splitting artifact changes, so staleness misses it. Every
  step after splitting ends by checking what it learned against the split decision. On
  a stop: does a candidate now pass a split test, or can the part no longer be built or
  bought as one thing? On a split: does a child no longer pass, must two always change
  together, or does something fit no child? If so it goes back to splitting, which
  decides. An end condition, because a rule to go back without one did not happen
  (Going back, #62). In `requirements` now; synthesis, design evaluation and build get
  it when written.
- **The split comes before the requirements.** Before a part is split, everything is
  verifiable at it (an account-recovery procedure can be observed from outside the
  product), so the criterion needs the children. Order per part: functional analysis;
  the split (whether the part splits or stops, and into which children); requirements;
  synthesis (decisions, units as in P12, interfaces, allocation, flowdown); design
  evaluation; cases (the place of design evaluation and cases is superseded 2026-12-01, see Flowdown, design evaluation and cases).
  Supersedes the order in which a part wrote its requirements before
  any of synthesis. The split and the rest of synthesis are two engine steps:
  - **Splitting** (step 2). Goal: whether the part splits or stops, and if it splits,
    its children, each with a purpose and the part's functions it contributes to.
    Allocation (`contributes_to`) moves here from synthesis: requirements cannot tell
    what only a child can verify without knowing which child does what. Inputs: the
    part's functions with their inputs and outputs, ~~its hazards,~~ the elicited
    constraints, what the parent gave it. (Hazards removed 2026-11-28: a part's hazards
    are answered by its requirements, which flow down; each child's functional analysis
    adds the hazards it introduces. The split has no use for them.) Outputs: entries in `parts.yaml` (purpose,
    `contributes_to`), and the decision once #46 exists; no units, interfaces,
    requirements or stack choices. It asks the `researcher` agent whether a known
    solution could do a whole part or function (a proven shape, a style, something to
    buy); that is evidence for stopping, while choosing between the options stays in
    synthesis. End: on a split, every function has a contributing child and each child
    is justified by a split criterion; on a stop, the stop rule holds; closing review
    clean; the builder agrees the children's purposes. Named "splitting" because
    "decomposition" already names functions with `parent: FUN`.
  - **Synthesis** (step 4). Goal: the design choices that meet the part's
    requirements, given its children. Outputs as in The level engine, less the
    allocation of functions: decisions with trade studies, units (P12), interfaces with
    items, ~~requirements flowed down into each child (#57)~~ (superseded 2026-12-01, see Flowdown, design evaluation and cases), derived
    requirements, the
    deployment view, the architectural risk pass. In a part that stopped: its own
    decisions (stack, libraries, storage) and its unit, only the interfaces it was
    given, nothing flowed down. A choice that changes the children goes back to
    splitting.
  - Requirements become step 3, design evaluation step 5, cases step 6.
- **Split or stop is a decision.** It is recorded when the decision schema exists (#46),
  not before. Going back can reverse it.
- **Split criteria.** Split when a part has more than one reason to change (Parnas: hide
  a decision likely to change) or more than one model and vocabulary (Evans: bounded
  context). Different technologies or dependency rules come in as requirements.
  Risk reaches the split only as requirements from STPA and STRIDE (Risk in the engine),
  not as a criterion of its own. Team boundaries (Conway) add no cut for one builder.
  - **Likely to change** (agreed 2026-11-30, #83) is the builder's knowledge or design
    knowledge: an interface to hardware, an outside service, an AI model and anything
    bought are likely to change unless the builder says otherwise, and the decision
    says which source it used. An answer that leaves the choice to the agent ("no
    preference, you decide") is neither evidence nor agreement: the decision stays
    proposed. Why: in the #83 greenhouse run four such answers became "nothing will
    change", and the product stopped with its sensors, motors and phone alerts in one
    part; Parnas's own example of a decision likely to change is the hardware interface.
  - **No trust-boundary criterion** (considered and kept 2026-11-30, #83). In the #83
    Pendentive run the cut lost two of the boundaries Pendentive's audit called right
    (the only route out; approving an act apart from doing it). Kept as above: trust is
    enforced by requirements answering the hazards and by synthesis's risk pass, which
    goes back to splitting when it needs a different cut. Known weakness: the risk pass
    checks only interfaces that exist, so a boundary inside a part holds only through
    its requirements. Reopen on evidence that a requirement did not hold it.
- **Stop rule.** Stop when no choice remains that touches more than one piece, and the
  part can be built or bought as one thing. Ours: no source gives a stop rule
  (INFERRED); the rerun tests it, including that the recursion ends. The skills teach
  splitting and stopping by examples more than by the rule.
- **No proven or novel kind of child** (agreed 2026-11-28). Splitting does not label a
  child as a known solution or a new one; every child runs the engine the same way and
  the stop rule is the only test. Why: a label is a judgement that would differ between
  runs. Known shapes still emerge: the researcher check brings them in as evidence at
  the parent's split, and a child that is a known solution meets the stop rule at its
  own split. A store, a server or a UI layer is a unit (P12), not a part.
- **Recording the split** (agreed 2026-11-28). One decision per part on whether it
  splits or stops; it does not list the cut. `parts.yaml` is the only source of which
  children exist (a part split if it has children not retired), and each child's
  `purpose` says why it is its own part. The part's `steps.yaml` points to that
  decision. A later change to the cut (a merge, a new child, a retired child) is its own
  decision that links only to the parts it touches, and supersedes the split-or-stop
  decision only when that itself changes. Why: superseding one decision for a merge
  would make every child stale. Parts have IDs, like every artifact links can name.
- **A child's functions are its own,** with `parent: FUN`; synthesis records which parent
  functions it contributes to (`contributes_to`). Unchanged; restated because a split
  does not hand a child a subset of its parent's functions.
- **Depth comes from the stop rule and the increment.** Only parts in the increment run
  the engine; a part outside it has a purpose and an interface. The first increment is
  an end-to-end slice through the parts it needs (walking skeleton, use-case slice), as
  in Increments.
- **v0.1.0 recurses from the start.** One split runs the same steps as the next, so a
  one-split limit saves no skill text. Supersedes "the product is the leaf" (Versions as
  a ladder). Flowdown (#57) and a thin increment step (#30) join v0.1.0; parts that stop
  are built, so the build skills are exercised.

## Flowdown, design evaluation and cases (agreed 2026-12-01, #57)

- **A requirement lives at the lowest part that can fully prove it.** A parent's
  requirement is satisfied by child requirements and the parent's own proof, which uses
  the children's results, does not repeat their tests, and checks what only the parts
  together show. A requirement that one child's proof fully proves belongs in that
  child (a pipe's flow requirement exists beside the assembly's only because the
  assembly's also needs other parts).
- **Every function still has a requirement at its own part.** Functions in practice take
  data from, or deliver through, more than one child. A parent proof that would add
  nothing to one child's proof is a warning: look for a missed interface, a function
  below the part's resolution or a requirement at the wrong level. A real case where
  none of these holds reopens this. Our research does not settle it (it names no
  same-level rule).
- **The parent does not write its children's requirements, and does not care how a child
  meets what it owes.** A child follows its `contributes_to` links to the parent's
  requirements and writes its own, with `parent: REQ` on those that help satisfy one.
  A child that cannot meet what it owes raises it with the parent (problems go up).
- **What the parent does set:** interfaces and budget totals.
  - An interface lives with the parent whose synthesis defines it (Links). ~~Its
    requirements are the parent's; each child finds the interfaces that name it and
    writes its own side.~~ (Superseded 2026-12-02, #86: the parent's synthesis writes
    the interface, the contract; each part named in its `between` writes its own
    requirements `of:` it, such as its share of a budget. A requirement about the
    whole, such as an end-to-end time, is an ordinary performance requirement of the
    parent, not an interface requirement.) Synthesis fixes the exact callable form
    (operations, data formats, errors) of every interface a case must call, a stopped
    part's outside interface included. The builder can send a poor one back to synthesis (Going back).
  - A budget total is a parent performance requirement. No new type.
- **Children propose the split of a budget.** Each researches what it needs and proposes
  a share with evidence; they negotiate, by messages or by rounds through files. ~~The
  agreed split is recorded at the parent, as derived requirements on interfaces
  (`of: IFC`, `parent:` the total, justified by a decision), because it touches several
  children.~~ (Superseded 2026-12-02, #86: each child writes its own agreed share as a
  requirement with `parent:` the total, and `of: IFC` where the share is on an
  interface; the parent keeps the total, its Analysis proof and the decision that
  records the split. Why: a requirement lives at the lowest part that can fully prove
  it, and a share is proved at its child. How the children negotiate is TBD.) If they cannot agree or meet the total, the parent resolves it or changes
  the design or the total. So children that share a budget each get to propose before
  any of them closes its design. Why: the parent does not know its children well
  enough to choose the shares well. Every budget total has an Analysis proof that
  states how the shares combine (a sum, a maximum, a product or something more
  complicated) and its assumptions, and the design evaluation runs it. No automatic
  sum in the validator: a combination can be more complicated than a sum.
- **One design evaluation over the whole tree in scope,** once its design is complete
  and before anything is built. Goal: whether the design can pass its proofs, and
  problems across parts that proofs may not cover (duplicate responsibilities, missed
  reuse, an unneeded design choice). For requirements it is an early run of the parent
  proofs against the proposed design (analyses done as far as they can be, tests and
  demonstrations walked through the interfaces); the real proofs must still pass. A gap
  it finds in a proof or an interface is fixed there. Each step's reviewer keeps
  checking that step's work. The validator runs at any time. Why: a round after every
  split plus a tree round is double work and risks never ending. Accepted cost: a gap
  near the top may show only after the work below it is designed. What happens after
  its findings is open (#85). It starts when every part in scope has closed synthesis
  (agreed 2026-12-02, #86).
- **Order:** design complete, then the design evaluation, then cases, then build, then
  prove, building and proving from the leaves up. Cases for different parts may be
  written in parallel; a part's cases are ready before its code. No leaf is built before
  the evaluation. Supersedes design evaluation and cases as each part's own steps 5 and
  6 run before its children, and building a leaf as soon as it stops.
- **A case author is given** the requirements and their proofs (a proof names a value
  without copying it), the callable interfaces, and how tests are written and run
  (language, framework, command) where the interfaces and project do not already
  settle it. Nothing about the code's internals. The author is never the implementer,
  and the implementer cannot change a case (P5).
- **A deferred child.** A parent requirement that needs a child outside the increment is
  deferred with the reason "other end out of scope" (Increments); a share the deferred
  child owes is reserved from its interface stub. The evaluation checks only what is
  fully in scope.
- **The increment step comes after the product's synthesis and before any child
  starts.** Scope is chosen by function, and each function's contributing parts are
  known from splitting, so a part outside the scope never runs and keeps only its purpose
  and interface. Supersedes the place after the product's cases (Increments, Flow).
- **A shared budget with no natural interface** (install size, memory): the shared
  thing is an external (the device's storage), each child has an interface to it, and each
  share is a requirement on that interface (`of: IFC`, `parent:` the total), written by
  the child (2026-12-02, #86). The synthesis that names the shared thing writes its
  `EXT-` file, as any step does for an outside thing not yet in the model (Types). No new type.
  Agreed 2026-12-01 "for now": revisit if it feels forced in a real case.
- **A part reads all of its parent** (agreed 2026-12-02, #86): whatever of the parent's
  model it needs, not only what its `contributes_to` links reach. No extra coverage
  rule for the parent's requirements: each requirement needs a proof at its own part,
  which covers it.
- ~~**Not yet in the skills** (the router's map and order, `requirements`, which still
  stops on requirements from a parent) or schemas (interfaces, `parent: REQ`,
  `of: IFC`).~~ In the router, `requirements` and the schemas since 2026-12-02
  (#86). Not yet: synthesis, design evaluation and cases, which are not written (#44,
  #48, #49).

## Verification (draft)

- Verification happens at the level where something is built. A requirement at level N
  is verified by (a) its children being verified, plus (b) level-N cases that cover only
  what the children cannot: interfaces, interaction, emergent behaviour.
- Validation ("the right thing") also applies at every level, scoped to that level: the
  feel of one UI element is validated low down.
- Methods: Inspection, Analysis, Demonstration, Test (standard in aerospace SE; EASA
  means-of-compliance codes are a finer taxonomy). An AI eval is a Test with a
  statistical criterion: dataset as the test article, judge as the instrument (to be
  calibrated), threshold with confidence as the criterion.
- Experience requirements are verifiable like any other: observable proxy + judge +
  threshold. Choosing the proxy is a decision.
- Proposed structure (vocabulary leaning: **method / proof / case / evidence**):
  - *method*: the category (Inspection, Analysis, Demonstration, Test). A field, not a row.
  - *proof*: one planned verification row: method, criterion, the requirements it
    ~~covers (many-to-many lives here)~~ covers, status. Superseded 2026-11-14 (#60): a
    proof covers one requirement (a row of NASA's verification matrix); a case may carry
    out the proofs of several requirements (the test plan), so the many-to-many lives
    on the case. Its level comes from where it sits in
    the tree ~~and gives its software name (unit, integration, system, acceptance)~~.
    (Removed 2026-11-30: datum's proofs and cases are for requirements at a part, so
    test-level names add nothing, and "unit" names something that runs separately.)
  - *case*: an executable piece (test function, eval run, scan script, checklist)
    that names the proof it implements (the "tag").
  - *evidence*: the result of running a proof's cases at a commit.
  - Verdicts are computed: requirement → proofs (declared on the proof) → cases
    (declared in the code) → results.

## Rigour in v0.1.0 (agreed 2026-10-19, #21)

v0.1.0 is an alpha: the minimum to take a greenfield repo to a software product with
datum.

- **One profile, not named as one.** It is built into the skills; choosing or switching
  profiles waits for #5 and #17.
- ~~**The full default as designed.** Nothing is cut before a test shows it does not pay;
  if it feels slow, that is a finding.~~ Superseded 2026-11-13 by Versions as a ladder of
  reference products: v0.1.0 is a thin pass, and techniques are deferred to the version
  whose product needs them, not cut. "If it feels slow, that is a finding" still holds.
- **Risk:** STPA (all four steps) and STRIDE, as in Risk in the engine. No FMEA.
- **No profile skips an engine step**, in v0.1.0 or later. Rigour changes what happens
  inside a step (which techniques are forced, how deep the review goes), never which
  steps run.

## Versions as a ladder of reference products (agreed 2026-11-13)

Replaces building each engine step fully before the next. The theory that
functional-analysis discipline pays off in synthesis and building was untested, and a
step's output format is fixed by the step that consumes it: built in full, a format
found wrong at build would mean redoing every step above it.

- **Each version is scoped to one reference product,** taken from needs to verified,
  running code. A version builds only what its product needs from each step.
- **v0.1.0 is a thin pass.** ~~Its product has one part (the product is the leaf), so
  synthesis does not decompose, and~~ (superseded 2026-11-28, #78: v0.1.0 recurses; see
  Parts, splitting and the level of detail) each step carries only its core techniques. What the
  product meets that the thin skills cannot handle is logged as a gap, and gaps feed the
  next version's scope.
- **Small products, rich in the method.** Tests cost less the smaller the product, so a
  product is chosen to exercise as much of the method as it can while staying small: a
  real loss, a need that is ambiguous until grilled, a numeric requirement, a real stack
  choice.
- **Each version gets a fresh product.** Skills are tuned on a version's results, so its
  product becomes training data. Measuring the next version on the same product would
  show fit, not generalisation. Earlier products become a regression set: rerun to catch
  breakage, never counted as evidence of improvement.
- **Each thin step is tested before the version's end-to-end run** (agreed 2026-11-13,
  #60): a failure end to end does not say which step caused it. Datum against a
  no-skill baseline on the behaviours a baseline can show; datum-only checks for
  following datum's own skills. Fixtures use a product that is neither the version's
  product nor the skill examples' product, and a blind evaluator, told nothing about
  datum, compares the two outputs.
- **Pre-registered.** Before a version is built, it states what it introduces and what
  result would show it works, as in `experiments/2026-11-05-fa-test`.
- **A rerun limit binds one test** (agreed 2026-11-14, #60). Inside a test, a failed
  behaviour gets at most the reruns its pre-registration allows. Fixes made after the
  test go to a new pre-registered test of the step, on a fresh fixture product: the old
  test's fixtures were tuned on, so they become regression checks, never evidence of
  improvement.
- **Measured by a hidden acceptance suite.** Each product has a private intent sheet (one
  answer to every ambiguous need) and a hidden suite written from it. Whoever answers the
  grilling (the developer or a simulated one) answers from the sheet. Datum and a
  no-method baseline are scored on the same suite.
- **The answers stay out of skill design.** The intent sheet and suite are written late,
  just before the run, by an agent whose output is not brought into sessions that write
  skills; they live in the experiment folder, read only by the rig. Skill examples use a
  different product. Otherwise the skills drift toward the product's hidden answers.
- **Issues.** One sub-issue per thing built in a step, with the milestone of the version
  that needs it. An issue closes with its version; expanding the thing later is a new
  issue.

**v0.1.0's product:** a duplicate-file finder and safe deduper. It scans a folder tree,
groups identical files, and replaces copies with hardlinks or moves them to a trash
folder. Loss: deleting the only copy. Ambiguous needs: which copy is kept, how symlinks
count, whether dry-run is the default. Numeric requirement: bytes read for files that
are not duplicates. Chosen from eight candidates (INFERRED, design reasoning only;
2026-11-13 session).

## Requirements in v0.1.0 (agreed 2026-11-13, #27)

- **A proof is its own file,** `PRF-` in the part's `proofs/` folder. Cases name a
  proof ID. ~~It stores `covers: [REQ]`, and one proof may cover several
  requirements.~~ Superseded 2026-11-14 (#60): it stores `covers: REQ`, exactly one;
  sharing a setup across requirements is a case's work. In the requirements test, proofs
  shared across requirements came out as copied, identical checks.
- **Reasons to exist in v0.1.0:** `of: FUN`, `answers: [HAZ]` and `source: builder`.
  `parent: REQ`, `justified_by: ADR` and `of: IFC` come from synthesis and enter the
  schema with the step that writes them. `answers` is a list: one requirement may answer
  several hazards.
- **The requirements step creates no topics** (agreed 2026-11-14, #61). Every
  requirement traces to a function (its result and its failure modes), a hazard or
  threat (STPA, and STRIDE from synthesis), or a constraint drawn out in elicitation.
  The step turns each into a pass/fail statement and settles the values the statement
  needs (a number, a response, a range) as in "A value is settled", with its reason:
  asking the builder, research or a spike, never invention. A topic it finds missing
  goes back to the step that owns it (Going back). Why: the requirements test (#60)
  missed data kept across a restart and input refusal, and requirements was the wrong
  place to think them up from nothing. So:
  - ~~**Failure modes are part of a function** (NASA SEH 4.3.1.2.2: inputs, outputs,
    failure modes): `writing-functions` describes them, including bad and out-of-range
    input, an interrupted run and the part being closed. A heavier functional analysis
    is accepted.~~ Superseded 2026-11-14 (#63) by the next bullet: a failure-mode list
    is FMEA, which datum does not use (Rigour in v0.1.0), and the two misses were not
    harms but gaps in what each function is.
  - **A function lists its inputs and outputs** (agreed 2026-11-14, #63; NASA SEH
    4.3.1.2.2 describes a function by inputs, outputs and failure modes). Each item is
    a thing someone would name, with an optional `holds`, no type or format. An input
    says where it comes `from` (a function of the part, or someone or something outside
    it); an output says who it goes `to`. `writing-functions` checks the flows: every
    output has a user, and an input from a function is one of its outputs; a gap is a
    missing function or overbuilding. No failure-mode field: the requirements step asks
    per input its valid range, the response outside it and, from an outside system,
    the response when that fails; per output, whether a function it goes to can run
    after the part is closed (then it is kept), and whether an interrupted run can
    leave it half-made. Why: in the requirements test the unwanted-behaviour question
    was asked and still missed input refusal and data kept across a restart, because
    the model held no inputs to check against ranges and no outputs to ask "used
    later?" of. This is design by contract at the level of a function. A heavier
    functional analysis is accepted.
  - **Elicitation looks for what applies to the whole part:** operating environment,
    human factors, standards and legal (from NASA SEH App C.4), each answered with a
    constraint or "none". Right-sized for its part; below the product most of it
    arrives flowed down. Settled 2026-11-14 (#64): it lives in `grilling`, as four
    areas covered before a round ends: where the part runs; the people using it;
    standards and legal; getting it into use and keeping it there (installing,
    updating, maintaining; stance research row 16, MCO). Every area gets an entry,
    "none" included, so a skipped one shows. Below the product, ask only what the
    parent's requirements and interfaces leave open; an entry may say what it was
    flowed down from. An entry that sets a limit is marked `constraint: true`, so the
    requirements step has a list to walk.
- **One requirement per condition with its own response** (agreed 2026-11-14, #65),
  the systems engineering way. Merging conditions that share a response, to stop the
  copied checks the evaluator saw in #60, was rejected: copies are a fault of the
  proofs, and a proof that needs several cases is written wrong. Above a leaf a
  requirement may be general ("if an input is malformed, the part shall refuse it and
  name the fault"), proved from its children's proofs, with the specific faults flowed
  down; what makes a requirement right-sized for its part is open in #57. (Settled
  2026-12-01, see Flowdown, design evaluation and cases.)
- **Requirements handed down from a parent are not settled** (superseded 2026-12-01, see Flowdown, design evaluation and cases; the
  stop in `requirements` stays until the skills carry it). Below the product, most of
  a part's requirements come from its parent's; how the child's requirements step reads
  them, and whether the parent's synthesis or the child writes them, is open (#57). A
  rule making handed-down requirements read-only was considered and not adopted: it
  does not answer the question. Not needed while the product is the leaf. Until then the
  step stops in any part that was handed requirements, and runs in any part that was
  not; it never names the product as the only case (every part is a part; the product
  is the top one).
- **A value is settled before it enters a measure** (forced, P13): by `grilling`,
  the `researcher` or `spiker` agent, whichever fits where the value comes from, or written
  `TBD` with an issue. No one technique is forced: forcing research was rejected.
- **No default verification method.** Every proof states a `rationale` (required): why
  this method gives enough confidence at least cost, and why cheaper ones would not do.
  A default of `test` was rejected: it invites a suite of thousands of tests that nobody
  chose.
- **The measure is the whole agreed shape** (Fields): metric, optional definition, unit,
  bounds of `{statistic, op, value}`, `TBD` allowed. Every bound is a pass level: no
  field marks a target apart from a must (Gilb's Goal against Must). Added when a
  product needs to trade values.
- **Grounded in sources** (`research/2026-11-13-requirements.md`). Each function is asked
  three questions, named as the sources name them: **functional** and **performance**
  (NASA) and **unwanted behaviour** (EARS). Revised 2026-11-14 (#61): ~~unwanted
  behaviour is asked by requirements~~; ~~it is answered for the failure modes the
  function lists~~ (superseded 2026-11-14, #63) it is asked of each input and output
  the function lists, in the EARS `unwanted` form. Writing rules come from NASA's checklist
  and the INCOSE guide: needed, stands alone, no word without a test, stated
  positively, a tolerance that matters.
- **Hazards: nothing forced.** Per hazard ~~the builder chooses~~ the way is chosen to
  prevent it (STPA's inverted condition), respond to it (STPA's "if it occurs, then…",
  the EARS `unwanted` pattern), both, or accept it with a reason. Some hazards are not
  worth preventing. Revised 2026-11-14 (#60): the way is settled like any value or rule,
  by asking the builder or by a method that supports it, with the reason in the
  rationale; the builder sees it at review and can change it.
- **No invented values or rules** (2026-11-14, #60). A number, limit or rule (rounding,
  what is kept on close, which inputs are refused, how a hazard is dealt with) is
  settled by asking the builder or by research or a spike, with no condition on which;
  otherwise `TBD` with an issue. In the test, datum invented a rounding rule because
  the rule spoke only of numbers. Revised 2026-11-23 (#73): ~~what is kept on close~~
  is not an example. Where a function reads an output after the part is closed, keeping
  it follows from the agreed functions (Class II): write it and report it. In the
  retest a run asked instead (N1b). What is kept with no function to read it, or for
  how long, stays the builder's choice.
- **No ready-made reasons in skills** (2026-11-14, #60). A table of when each option
  fits is copied instead of reasoned: every proof's rationale repeated the `test` row.
  Skills define the options and ask for a reason in the requirement's own terms.
- **No invented values, stricter than NASA.** NASA prefers a best estimate marked TBR;
  datum writes `TBD` with an issue, because an agent's plausible guess is read later as
  agreed.
- **Rigour fits ordinary software.** The default keeps only rules that stop waste: a
  rationale for every proof's method, an analysis that states its assumptions and worst
  case (Pendentive L6), a proof runnable in the current increment (L4), no risk to real
  data. Aerospace rules (safety-critical by test, a risk assessment for analysis-only
  proofs, two independent analyses) are candidates for a safety profile (#5), not
  defaults. The four method names are shared with NASA and ECSS; where the lines between
  them fall is datum's.
- **Schemas and scripts ship in the plugin** (`schemas/`, `scripts/` in this repo), never
  in the builder's repo. The agent's reference for a file is the technique that writes
  it ("The file" section); the schema enforces it. So the two cannot drift, a check in
  this repository validates every YAML example in a skill against its schema. Copying
  schemas into the builder's repo was rejected: the copies drift from the plugin
  version. A schema change in a later plugin version can fail an existing model;
  migration is not designed yet.
- **Coverage is not the validator's** (every function has a requirement, every
  requirement a proof): it judges completeness, so the reviewer (#56) checks it in
  v0.1.0.

## Completeness (agreed in concept 2026-11-22, #67)

Evidence: `research/2026-11-15-functional-completeness.md`; the wording of a lens waits
for `research/2026-11-22-review-perspectives.md`.

- **Complete means complete against named lenses, plus the builder's walk.** No source
  claims a method that makes a set complete against what people need; each method finds
  only the gaps its own model can show. So datum names the lenses a set was read
  through and claims "complete for its scope, against these lenses", never "complete".
  The needs (the elicitation record) are the reference every lens reads against; the
  builder's walk is the only check on the needs themselves. This refines P7.
- **A lens** is one way of reading a set of artifacts for gaps: what it walks, the
  reader's viewpoint, and a stated table or list the reader builds while walking,
  answering a few fixed questions as they build it ("build X; in doing so, ask…"). For
  the data lens the table is the items with see, change and remove columns. It is not a
  type: no ID, no file. It reads artifacts that already exist. A lens becomes a type
  only if it needs something no artifact holds. Why the building step: in the
  experiments every reading technique had one, and the checklist, the same questions
  with nothing to build, did no better than ad hoc reading
  (`research/2026-11-22-review-perspectives.md`, VERIFIED); that the building step is
  the cause was not tested. Revised 2026-11-22 from "one question per lens".
- **A review is one reading per lens**, each from its stated viewpoint, not a
  checklist. Why: in the one controlled comparison found, defined reading beat ad hoc
  and checklist reading (Porter et al. 1995, VERIFIED-secondary). This is where
  reviewer viewpoints (deferred from #69 until the #62 scores) are expected to land.
- **First lenses for functional analysis:**
  - *Scenarios:* each step of each scenario; can it be done?
  - *Data:* each item the builder gives or the part keeps, read off the functions'
    inputs and outputs; can the builder see it, change it and remove it, and if not,
    did they choose that? CRUD as a question, never as function names (item 15 of
    `research/2026-10-18-functions.md` stays).
  - *Events:* each scenario trigger, each timed event and each event from outside the
    product; does it get a response?
  No separate state lens: for ordinary software, state is mostly what is stored and
  "first use or after a restart", which the data and event lenses cover.
- **A lens is added only when a miss turns up that no current lens could show,** and is
  recorded with the miss that earned it. The data lens's miss is the N1 home town (#62).
  Growing the steps for this is accepted: a complete set of requirements is the point.
- **Gaps a lens finds** follow "Gaps and who decides" (Going back).

## Risk in the engine (agreed 2026-10-17)

Risk is a technique, not a step of its own. It appears twice in every part, as in
ARP4761 (`research/2026-10-risk-methods.md`). Revised 2026-10-19 (#21): STPA runs whole
at every part, split across the two places; no level exception.

- **In functional analysis:** STPA step 1. At the top part: the losses and the product's
  hazards. Below: only the hazards this part's functions introduce, usually none; each
  hazard links to at least one loss, so losses (top part only) are the one link that
  crosses levels. A cause of an inherited hazard is not a new hazard: if no parent requirement
  covers it, it goes up as an issue (agreed 2026-11-05). Inherited hazards are not listed again: they arrive answered, as
  flowed-down requirements.
- **In synthesis, the architectural risk pass** (after `defining-interfaces` and
  `deployment-view`): STPA steps 2–4 (control structure among the children, unsafe
  control actions, loss scenarios) and STRIDE (spoofing, tampering, repudiation,
  information disclosure, denial of service, elevation of privilege) on every interface
  that crosses a trust boundary. The pass runs in every part's synthesis; with nothing
  to find, it records so. They generate derived requirements.
- **Form (agreed 2026-10-21, #18).** A loss is `LOS-`, one file per loss, in
  `product/analysis/` only: the statement (what must never happen), who it happens to
  (`to`: user, builder, third party) and `from: [ELI-XXXX#n]`. Every loss is reached
  by at least one hazard; a harm the product cannot lead to is not a loss, and its entry
  is marked `out_of_scope` with the reason. It gets its own ID because
  hazards at every level link to it. A hazard is `HAZ-`, in its part's `analysis/`: the
  statement (a state of the part that, under bad conditions, leads to a loss),
  `losses: [LOS]` (at least one) and `arises_from: [FUN]`. `HAZ-`, not `RSK-`: it says
  what it is, and leaves `RSK-` free for a profile whose risk assessment needs it. The
  form of STRIDE threats is settled with synthesis. Needs stay numbered entries in the
  elicitation record (`ELI-XXXX#n`): they turn into scenarios and functions, and add
  nothing to a model that is built correctly. A need or loss that goes no further
  stays in the record with `out_of_scope: <reason>`. The interface item's control, feedback or
  data field is deferred to synthesis.
- **Answering:** a hazard is answered by requirements at its own level (`answers: HAZ`),
  or accepted by an ADR. Those requirements flow down with `parent: REQ` like any other
  (written by the child: see Flowdown, design evaluation and cases);
  the trace from a child requirement to the hazard is computed through its parents.
- **No new artifacts for the views.** STPA's control structure and STRIDE's data-flow
  diagram are generated from parts, units, externals and interfaces. The control
  structure needs one field per interface item (control, feedback or data; the item
  already names its sender). Form in #18.
- **Trust boundary:** an interface is presumed to cross one when either end is an
  external or its ends sit in different units; the builder can mark others. A part
  that spans units before it is decomposed is presumed to cross.
- STPA is safety engineering (Leveson), not a software convention; its skill explains it
  rather than assumes it.
- **FMEA is not in the default profile**, only in the critical one (interface FMEA).
  Corrects the earlier draft, which named FMEA on parts and interfaces.
- Requirements that interact can create risk (Pendentive's exactly-once rules made
  retrying impossible). Such conflicts are caught in the requirements step's closing
  review when they show from the requirements alone, and in design evaluation when they
  need the parts.

## Types (v0, agreed 2026-10-16)

A type is in v0 only if an engine step makes it and a step or check uses it (P9).

| Type | Made by | Used by |
|---|---|---|
| function | 1 Functional analysis | requirements (`of`), child functions, parts (`contributes_to`) |
| requirement | 2 Requirements | proofs, child requirements, the next level |
| proof | 2 Requirements (the verifiability gate) | cases, verdicts |
| part (`PRT-`) | ~~3 Synthesis~~ 2 Splitting (2026-11-28, #78) | the next level (each part runs the engine in turn) |
| interface | 3 Synthesis | proofs at its level |
| unit | 3 Synthesis (deployment view, P12) | the rule that an extra unit cites a decision |
| decision (`ADR-`) | 2 Splitting (split or stop, changes to the cut), synthesis (trade study), and any recorded choice | `steps.yaml` (splitting), derived requirements, units, impact analysis |

Step numbers in this table predate splitting (2026-11-28, #78): requirements is now
step 3 and synthesis step 4.
| risk | the two risk passes | the requirements that answer it |
| external | ~~product-level functional analysis~~ ~~any part's functional analysis, in its `externals/`, for an outside thing its functions name that is not yet in the model~~ any step that names an outside thing not yet in the model, in its part's `externals/` (functional analysis and synthesis alike) (superseded twice 2026-12-02, #86; why: the product is expected to have the fewest external interfaces, since a full-product loop is usually proven by reaching its externals through the children, and the product's requirement only ties those together; so externals are written mostly below the product) (the user, the host, outside services and APIs) | interfaces (`between`); generated views such as a README or an installer |

- **Not files of the model:** a *case* lives in code and names its proof (a tag); a
  search for the proof ID finds every case, in any file or language. *Evidence* is
  generated output at a commit. "Means of compliance" is replaced by proof.
- **Not a type: technique outputs.** Scenarios, spike results and research live in the
  part's `analysis/` folder, for every engine step. Each technique defines its output's
  format in its skill reference; the validator checks only that references to them
  resolve, so each output has a stable ID. An output exists only if a model artifact
  cites it (P9). Scenarios are forced at product level (P13), and product functions cite
  the scenario they serve. A trade study is not a separate output: it lives inside its
  decision (the alternatives considered).
- **Need is not a type** (agreed 2026-10-17). Needs live in an elicitation record
  (`ELI-`), the output of grilling, an analysis output like a research report. The chain
  is function → scenario → elicitation record.
- **Not a type in v0:** open question. It is a `TBD` in the field it blocks (a spike
  trigger) plus a GitHub issue for the work. This narrows Q-6.
- **Constraint is not a type:** it is a requirement with `source: builder`. A field
  names a role, never a person (`research/2026-10-16-pendentive-audit.md`, L9).
- **Unit vs part.** A part is a logical building block (arc42); a unit runs on its
  own (process, container, store; arc42 deployment node). Parts share a unit unless a
  requirement forces them apart; a part goes where its technology runs; each
  lowest-level part runs in one unit; an interface that crosses units gains a
  transport, a format and failure modes. Units may nest (agreed 2026-11-30): a process
  in a container on a machine in a region, as real deployments do; a lowest-level part
  runs in one innermost unit. How nesting is stored is decided with synthesis (#44).
- **File layout (agreed):** one file per artifact, in a folder per part per type, under
  one root, e.g. `.datum/model/product/agent-runtime/requirements/REQ-7K3Q.yaml`. Chosen over one YAML file per part per type
  on agent cost, merges and tool limits, with equal accuracy
  (`research/2026-10-16-layout-simulation.md`). The content is YAML throughout: prose is in
  fields (`statement`, `rationale`) that a schema can require. Policy: structure where
  possible, until a need for unstructured content is shown.
- **Root folder** (agreed 2026-10-21): everything datum writes in a builder's repo is
  under one hidden `.datum/` folder: the model in `.datum/model/`, later the config file
  (#17) beside it. `model/` alone clashes with the code's own folders (ML models, MVC).
  Hidden is workable: on Claude Code 2.1.306, its Grep and Glob tools find files in
  `.datum/` (VERIFIED by a test run, not documented); `rg` from Bash skips them, so
  skills name the path rather than leave it to be searched. `.datum/` must never be
  gitignored (Grep skips gitignored files). Datum's scripts and schemas ship in the
  plugin, never in the builder's repo.
- **Deployment view:** `.datum/model/deployment/units/`, beside `.datum/model/product/`. Not
  `deployment/` at the root, where a codebase keeps its deploy configuration.

## Links (agreed 2026-10-16)

Each link is stored once, in one direction; the reverse is computed (search or a trace
command), never stored.

- **Containment comes from the folder.** A part is an entry in its parent's `parts.yaml`; its own artifacts live in its folder. A part has no `parent` field.
  The top part too (agreed 2026-12-02, #86): it is the one entry of
  `.datum/model/parts.yaml`, so it has a `PRT-` ID. The product's functional analysis
  writes that entry.
- **A function's `from` and `to` name an ID** (agreed 2026-12-02, #86): a function of
  this part, or the part (`PRT-`) or external (`EXT-`) at the other end. What crosses
  and in what form is in the interface and the requirements on each side.
- **Functions belong to the part they describe.** A part's own functions are written by
  that part's functional analysis, one level down, each with `parent: FUN` (functional
  decomposition). A function may store `serves:`, the scenarios it serves (a gate
  requires it at product level).
- **Allocation is a design choice of ~~synthesis~~ splitting** (revised 2026-10-17;
  moved to splitting 2026-11-28, #78, so read "splitting" for "synthesis" below). The part entry
  stores `contributes_to: [FUN]`, the functions of this level it contributes to. Several
  parts may contribute to one function; the children's functions split the work below.
  Recorded at synthesis so that design evaluation can check that every function has at
  least one contributing part, and so that parts outside the increment, which get no
  functional analysis yet (P7, P14), still record their purpose as a link. Functional
  decomposition and allocation are separate facts, as in classic SE; the earlier
  position merged them.
- **Requirements are never passed down whole.** A requirement is verifiable at the level
  it is written. ~~Flowdown writes child requirements in the part's folder with
  `parent: REQ`; that is the allocation.~~ (superseded 2026-12-01, see Flowdown, design evaluation and cases: the child writes them.) A parent is verified by its children plus its
  own level's proofs (see Verification). When a parent changes, its computed children are
  revisited.
- **A requirement has at least one reason to exist**, any of: `of: FUN` (the function it
  constrains), `parent: REQ`, `justified_by: ADR`, `answers: HAZ`, `source: builder`.
  None is an error.
- **Proofs** store ~~`covers: [REQ]`~~ `covers: REQ`, one requirement (revised
  2026-11-14, #60). Cases name the proofs they carry out, one or several; a proof does
  not list cases.
- **Decisions** store `supersedes: ADR` (the old one's state is computed) and
  ~~`drivers: [REQ]`, the requirements it serves~~ `drivers:` (required, at least one:
  functions, requirements or `ELI-…#n` entries, since splitting decides before the
  part's requirements exist; revised 2026-11-28, #46), for impact analysis. Revising a
  decision is one new entry (L5). A decision that changes parts stores `parts: [PRT]`.
  Drivers and parts point opposite ways: a decision is revisited when its drivers
  change, and its parts are revisited when it changes. All of a decision's links stay
  in its own part. A `proposed` decision supersedes nothing until it is agreed.
- **Steps link to the split decision** (2026-11-28, #46): `steps.yaml` stores
  `splitting: {closed_at, decision: ADR}`, which must name the part's current decision.
- **Interfaces** store `between:` their two ends (part or external) and live in the folder
  of the part whose synthesis defined them. A refining interface stores `parent: IFC`.
  A requirement's `of:` may name a function or an interface. A unified interface style
  is a decision at the higher level that the children follow.
- **Reference rules, one rule each** (agreed 2026-12-02, #86, P15): `of: IFC` names an
  interface whose `between` includes this part; `parent: REQ` names a requirement of
  the part directly above; an interface's `parent: IFC` names an interface of the part
  directly above; an external end only has to resolve.
- **Units:** every part with no children in the model stores `units:`; a parent's units
  are computed from its children. A unit stores `justified_by: ADR`, except the default
  unit.
- **Hazards** store `losses: [LOS]` and `arises_from: [FUN]` (Risk in the engine,
  revised 2026-10-21). Requirements store `answers: HAZ`; a decision may store
  `accepts: [HAZ]` and must state the consequence accepted. A hazard is computed as
  answered, accepted or open. Threats wait for the design of synthesis's risk pass.
- **Open:** whether design evaluation's
  "every requirement is handled" can be computed without `allocated_to`: own proof at its
  level, or children written at synthesis, or reach through its function's children.

## Fields (agreed 2026-10-16)

Tried on real rows in `research/2026-10-16-schema-trial.md`. Schemas, like the pattern
list, techniques and skills, belong to datum; a project uses them and does not extend
them.

- **YAML hygiene.** No key or plain value may be a YAML 1.1 boolean word (on, off, yes,
  no); the validator refuses boolean keys.
- **Requirement statement** follows EARS: `statement` plus `pattern` (ubiquitous, event,
  state, unwanted, optional, complex, none; `complex` renamed from `compound` on
  2026-11-13 to match EARS). The validator warns on `none` and on more than one "shall". A pattern of our own is added only after the pilot shows a recurring
  misfit.
- **Measure.** One metric per requirement, with any number of bounds on it
  (`{statistic, op, value}`, e.g. p95 and p99), like a tolerance band. The statement
  holds `{measure}` exactly once when a measure exists, so the number is stored once.
  `value: TBD` is allowed and is a spike trigger. A metric's definition is inline in v0.
- **Proof criterion** holds how we will know: the pass condition, sample size,
  confidence, bound, conditions. It refers to the requirement's measure and never copies
  it. The case holds the test article (a held-out set, the judge); evidence holds the
  result.
- **No `kind` field.** Safety, interface, constraint, performance and functional are
  computed from links and fields.
- ~~**Rationale** is required when a measure exists, or when the requirement chooses a
  response over an obvious alternative (refuse, ignore, report, block); the second is a
  review check, not a validator rule. Otherwise optional, and it never restates links.~~
  Superseded 2026-11-14 (#61): **rationale is required on every requirement**, as NASA
  asks (SEH App C.3): why it is needed, and what it assumes. One that only restates the
  requirement or its links fails review. The narrower rule left hazard answers out
  while the hazard rule asked for a reason (#60).
  *Why this part holds it* goes once in the part's `purpose`.
- **Part folders** are slugs, and the part names its folder in a `folder:` field.
- **Interfaces** list the `items` that flow, each with its sender.
- **Part entries** (2026-11-28, #46) hold `id`, `status`, `folder`, `purpose` (the
  decision the part hides or the model it holds) and `contributes_to`; the earlier
  `name` is dropped, as `folder` is the name. Schema: `schemas/parts.yaml`.
  `contributes_to` is optional (2026-12-02, #86): the top part contributes to nothing
  above it, and splitting's end condition asks it of every child.
- **Decisions** hold ~~the trade study as `options`~~ `decision` (the choice, stated
  once), `reason`, and the trade study as `alternatives: [{option, why_not}]` (revised
  2026-11-28, #46; schema `schemas/decision.yaml`); `accepts:` requires `consequence:`
  (not in the schema until a step accepts a hazard);
  `evidence:` cites analysis outputs.

## Validator and gates (agreed 2026-10-16)

- **The validator** checks invariants true of every artifact on every commit. Its rules
  are the same at every level and for every artifact of a type; an exception needs a
  very good reason.
- **The validator checks mechanics, never quality** (agreed 2026-10-21): that files
  parse, fit their schema and are named by their ID; that IDs are unique; that links,
  `#n` included, resolve; that numbers are unique; that a link's target sits where the
  structure says (a `parent` function in the part above). Whether the model is good or
  complete is for gate checks and the reviewer. A rule that judges does not go in, so the
  validator stays small (Pendentive's grew to 672 lines, audit L8).
- **Gate checks** run when an engine step is closed (P11). Level- or step-specific rules
  live there, e.g. product functions serve a scenario before product-level functional
  analysis closes (P13). `serves:` is an ordinary optional field at every level.
- **Each step brings its own schemas and validator rules** (agreed 2026-10-21). When a
  step skill is drafted, the types it writes get their schema and their cross-file rules
  (links, `#n` references, gates) in the same piece of work. Types no built step writes
  yet stay unported; the trial drafts in `experiments/2026-10-16-schema-trial` are the
  record, not the source.

## IDs and references (agreed 2026-10-16)

- An ID is a type prefix plus 4 characters of Crockford base32, e.g. `REQ-7K3Q`, minted
  by a script that checks existing IDs. The validator catches a collision between
  branches. No part in the ID, no sequence numbers.
- The file name is the ID. An ID never changes and is never reused. A move is `git mv`.
- Links name IDs only, never paths. Analysis outputs get IDs the same way (`ELI-`,
  `SCN-`, `SPK-`, `RES-`).
- Parts use the prefix `PRT-` (agreed 2026-11-28, #46): everything a link can name has
  an ID, and a folder name changes on a rename.
- Decisions use the prefix `ADR-` (agreed 2026-10-19, #20), the name developers know,
  for every recorded choice, not only synthesis ones; their folder stays `decisions/`.
- Only decisions are superseded. Other artifacts are edited in place (git is their
  history) or set to `retired`; nothing is deleted.

## States (agreed 2026-10-16)

Only states a person decides are stored: `draft → agreed → retired`; for a decision
`proposed → agreed`. Everything else is computed, never stored: *built* (a case exists),
*covered* (a proof covers it), *verified* (evidence passes at a version's commit; see
Build and verify), *answered*
(a requirement answers a risk), *superseded*. The model is ahead of code during every
build (P4); code ahead of the model is the defect. Per-type states beyond these: open.

**Step state** (agreed 2026-10-17). Closing a step is a decision of the builder, so it is
stored: one file per part, `.datum/model/<part>/steps.yaml`, with a fixed schema the
validator checks, e.g. `functional-analysis: {closed_at: "<commit>"}`. *Stale* is
computed: model files of the part changed after the closing commit. The router reads
these files; GitHub issues hold the queue of work and never mirror model state.

## Skills (agreed 2026-10-17)

Settles Q-3. Evidence: `research/2026-10-skill-granularity.md`,
`research/2026-10-17-skill-tiering.md`.

- **Three tiers.** A router (`datum`) that reads the state on disk and names the next
  step. Step skills, one per engine step and around it. Technique skills, each how to
  do one thing well with its conventions and output format.
- **A step skill** opens with the stance, then its goal, its techniques in order with
  the condition that makes each encouraged, forced or banned (P13), its end condition,
  and where subagents are used. The stance is the same block at the top of every step
  skill (the top survives compaction), copied by hand.
- **The stance** (draft, 2026-10-18, from `research/2026-10-18-stance.md`; tested with
  the skills, not before): understand the step's inputs and outputs first; the simple,
  lean solution that fits the existing architecture; write only what a later step uses;
  stay inside datum's steps unless the builder agrees; ask on the builder's choices; say
  what is missing or assumed; research before a convention or changing fact enters the
  model; judge "done" from what something must cover; name the evidence. The text is in
  the router (`skills/in-progress/datum/SKILL.md`).
- **Skills follow the writing guide** in `research/2026-10-18-stance.md` (agreed
  2026-10-18): plain imperatives, rules as trigger plus action, no MUST by default,
  standing rules first, short files.
- **Every skill is invocable by the builder.** Ideally only `datum` is invoked.
- **Packaging: each technique is its own skill** (agreed 2026-10-18, by test). Against
  reference files inside the steps, separate skills won on the validation queries on
  Sonnet and Haiku and in a real local setup, by a small margin, and need no
  copies. A skill hidden with `disable-model-invocation` cannot be called by a step.
  Evidence and caveats: `research/2026-10-18-packaging-test.md`.
- **Lessons for writing skills** are in that note (17, each labelled); read them before
  writing or changing any skill. The ones that change the design: datum's setup writes a
  line into the project's CLAUDE.md telling the agent to load `datum`; the router names
  its only exceptions; a technique is loaded before its output is produced; no
  placeholder text ships in a skill.
- **Quality references are curated:** what matters, in plain words. Never a standard pasted in.
  Sources live in the research note behind the skill, not in the skill: the agent does
  not use them, and they cost context on every load (agreed 2026-10-18). The writing and the reviewing technique of a type
  read the same reference.
- **Grilling** is one technique at every level. Forced at the start of every part's
  functional analysis that has no elicitation record yet (corrected 2026-10-18, was product
  only; revised 2026-11-06, the record shows grilling is done, as `steps.yaml` closes only with the step;
  evidence in `research/2026-11-05-fa-test.md`). Afterwards, at any level and after any technique, triggered when
  a finding can be settled only by the builder: a preference, a priority, a premise, a
  trade between goals.
- **Every step ends in a review loop** with a subagent that did not do the work,
  against the step's end condition, the quality references and the stance. Findings go
  straight back to the agent doing the step, which fixes them, and the review runs
  again. The builder closes the step when neither the working agent nor the reviewer
  has issues left above a severity threshold. Targeted reviews of one piece (a trade
  study, a walk-through) are triggered inside a step.
- **Severity of a finding:** *blocking* (breaks the end condition, or an artifact is
  wrong) and *should fix* (weakens the work: unclear, unjustified, an alternative
  missing) keep the loop going; a *note* is shown to the builder at closing. The working
  agent may reject a finding with its reason; if the reviewer does not accept it, the
  disagreement goes to the builder (a grilling trigger). The loop ends clean or with a
  question for the builder, never after a fixed number of rounds. #4 may refine this.
- **The review runs before the builder is asked** (agreed 2026-11-14, #61). Questions
  reach the builder once, after the working agent and the reviewer agree, together with
  any disagreement they could not settle. In the requirements test rerun the reviewer
  was skipped in 4 of 7 runs that stopped to ask first (#60). In the requirements step
  (2026-11-14, #65), a value only the builder can give stays `TBD` until that batch;
  after the answers the validator runs again, and the reviewer again only on a
  requirement whose meaning changed beyond a value filled in. Extended to functional
  analysis (2026-11-23, #69): its reviewer lists what goes to the builder instead of
  checking the builder's agreement, and the builder goes through the functions after
  the review. In both steps the loop ends when the review is clean, or when each
  finding left is an upheld rejection or waits on the builder's answer.
- **A technique is loaded before its output is produced** (agreed 2026-10-18): before
  writing or changing an artifact, a record or a looked-up fact, the agent loads the
  technique that makes it. A question gets an answer grounded in the model and an offer
  to run the technique. Since 2026-11-09 (#25) the answer itself is given with the
  technique loaded, and the step points to the technique instead of paraphrasing it:
  without the body, runs answered from the step's summary and broke its rules. A hook
  that enforces this on writes under `.datum/model/` is parked.
- **Reviewers are per step, not per type** (agreed 2026-10-18): one reviewer per engine
  step, against that step's end condition, the quality references and the stance. Each is
  an agent in `agents/`, not a skill: the review is always done by a subagent, and an
  agent is not in the skill listing, so it cannot shadow a technique. `increment` and
  `verify` have no reviewer agent (agreed 2026-10-18): they close on computed checks
  (scope coverage, stubs on the demonstrated path, evidence at one commit) and the
  builder's word.
- **Agent settings** (agreed 2026-11-28): every datum agent leaves `model` and `effort`
  out, so it follows the builder's session (or their default subagent model). Why: no
  test supports a pin, a model alias changes meaning with each release, and the builder
  already chooses cost through their session. A role is pinned only after a test shows
  it fails on a cheaper model, or does as well on one; the pin goes in the agent's
  frontmatter and the test is named here. `tools` lists only what the role needs: the
  reviewers read, the researcher also searches, fetches and writes its record, the spiker runs and
  writes code and fetches documentation (the
  frontmatter cannot limit Write to `analysis/`; the agent's text does).
- **Reviewers run in the background; the steps wait for them** (agreed 2026-11-28, #75).
  No agent frontmatter field forces a subagent into the foreground; only `background:
  true` exists, and in interactive sessions with fork mode on (the default) Claude
  cannot wait for a subagent at all. Claude does wait for a background subagent's
  completion before reporting its results, so the steps' "wait for the findings" clause
  is the lever. datum does not tell builders about the user setting that turns fork
  mode off. Source: code.claude.com/docs/en/sub-agents.md.
- **Script runtime** (revised 2026-10-21): plain shell for trivial pieces (IDs, staleness
  through `git diff`); everything else Python scripts that declare their packages inline
  (PEP 723) and run with `uv run`, so PyYAML and jsonschema are used, not rewritten.
  `uv` is a requirement for running datum; the router checks for it and says how to
  install it. The 2026-10-18 position (standard library only, no packages) cited P3, but
  P3 keeps datum off the product's stack, not off packages; its real cost was a YAML
  parser and a schema checker of our own, both easy to get subtly wrong. Packages run in
  uv's cache and never touch the project. Later option: a datum package for `uvx`.
- **Scripts for agents** are written when a step needs one, as with types (P9).
  Candidates: validate, stale, trace (links up and down from an ID), coverage (every
  parent has a child, every function a requirement, every requirement a proof).

### Going back (agreed 2026-10-17)

One mechanism, no explicit "reopen" command:

1. Any artifact may change at any time. A superseding decision needs the builder's
   agreement.
2. Staleness is computed: a step whose artifacts changed after its closing commit, every
   later step of that part, and every part whose inputs link to the changed artifact.
   A step is also stale when an earlier step's artifacts changed after its own closing
   commit, so closing the earlier step again does not clear it (agreed 2026-12-02, #86:
   in the logbook rerun the product's functional analysis closed again and its
   splitting was never reopened).
3. The router sends work to the highest stale part first, at its earliest stale step.
4. The builder re-closes each stale step after a review loop over what changed and what
   links to it. A revisit that changes nothing closes quickly.

- **Across levels, problems go up, changes do not.** ~~A level that finds an input
  infeasible or conflicting raises it (an issue and a grilling trigger); the parent's
  step makes the change, under its own review loop.~~ (Superseded 2026-12-02, #87: a
  step changes only its own part's files. A gap in another part, above, below or
  beside, is raised with that part (an issue and a grilling trigger), and that part's
  step makes the change, under its own review loop. One bullet of the stance. Why: in
  the logbook rerun a child added functions to the product and edited the product's
  `parts.yaml` in its own closing commit, so the product's splitting was never
  reopened. Enforcing it in code is #88.)
- **Across increments:** a later increment can make built items stale; their verdicts
  are then computed as unverified (P4). Rework that blocks the current increment joins
  its milestone; otherwise it is an issue for a later increment.
- **Gaps and who decides** (agreed 2026-11-22, #68). A gap is something a step finds
  missing or wrong in an earlier step's artifacts. Every gap a step finds ends as one of
  three outcomes before the step can close: added, left out on purpose with a reason, or
  raised. This is an end condition of every step. Who decides depends on the class,
  after configuration management's Class I / Class II changes (EIA-649, MIL-STD-973;
  from memory, not checked against the standards):
  - **Class I, the builder agrees:** the gap adds scope or alters what was agreed (a new
    function, a changed value, something dropped). It goes in the step's batch of
    questions with a recommendation, so it is one round, not one question per gap.
  - **Class II, it happens and is reported:** the gap brings the model in line with
    what is already agreed (a missing link, a requirement that follows from an agreed
    function, wording).
  Either way the change goes in the earlier step's artifacts, which makes that step
  stale (point 2), and the later step never writes around the gap. The rule is one
  bullet of the stance, so every step carries it in the same words; ~~a step's Inputs
  paragraph keeps only gaps in the parent part (problems go up)~~ (superseded
  2026-12-02, #87: a gap in another part is a stance bullet too, see above). Why: in the
  requirements retest (#62) the N1 home town could be set but not seen, and the
  requirements step had a rule to send gaps back but no end condition that made it
  happen (`research/2026-11-15-functional-completeness.md` §2.3).
- **Subagents** for independence (review; cases apart from implementation, P5), for
  read-heavy work where only the conclusion matters (research, codebase surveys), and
  for parallel independent pieces (scenario walk-throughs, leaf parts). Never for
  grilling or for a choice the builder must agree to: a subagent proposes, the main
  session decides with the builder.
- **Proof vocabulary in techniques:** `writing-requirements` → `writing-proofs` (which
  verification covers a requirement, by what method, against what criterion) →
  `writing-cases` (the test code, in build). Functions are never verified;
  requirements are.

### Step designs (first draft; techniques are names, not yet written)

**Functional analysis.** Goal: the functions of this part (flows between
functions dropped 2026-10-18: nothing consumes them yet), complete for its scope, plus
the losses it could cause. Techniques: `grilling` (forced at the start of every part with no elicitation record), the `researcher` agent (triggered by an unfamiliar domain or a possible existing
solution), `writing-scenarios` (forced at product level), `writing-functions`,
`losses-and-hazards` (STPA step 1, at every part, due by the end condition; below the
top, only the hazards the part introduces; see Risk in the engine),
the `spiker` agent (doubt about feasibility). At product level the weight is
on grilling and scenarios; below, on writing functions. End condition: every scenario
step is done by some function; every function serves a scenario (product) or a parent
function (below); every elicited need is in a scenario or marked out of scope; losses
are listed (top part) and every hazard links to a loss; no feasibility doubt without a spike or a TBD issue; closing review clean.

**Requirements.** Goal: the requirements that say each function is attained, and how
well where the builder, a hazard or a budget cares; plus constraints and allocated
budgets; each with a proof. Inputs: functions, hazards, the builder's constraints
(product level) or ~~the requirements the parent's synthesis wrote (below)~~ the
parent's requirements on the functions the part contributes to and the interfaces that
name it (superseded 2026-12-01, see Flowdown, design evaluation and cases). Techniques:
`writing-requirements` per function (attained, how well, unwanted behaviour),
requirements answering hazards, `writing-proofs`, `grilling` (a value only the builder
knows), the `researcher` agent (a value already established elsewhere), the `spiker`
agent (a measurable TBD). The closing review also looks for conflicts visible from
the requirements alone. No bound on the number of requirements: scope is bounded by the
increment (and, since 2026-11-28, by where a requirement is proved: see Parts,
splitting and the level of detail). End condition: every function has at least one requirement `of: FUN`; every
hazard answered, accepted or open with an issue; every requirement has a reason and a
proof with a criterion; every TBD has an issue; validator clean; closing review clean.

**Synthesis.** Goal: the design choices that meet this level's functions and
requirements. Techniques, in classic order (IEEE 1220): grouping functions into
candidate parts, the `researcher` agent on what exists (buy or build), `trade-study` per
significant choice (forced for the stack at product level), the `spiker` agent (options
that cannot be ranked on paper), allocation and derived requirements, `defining-interfaces`,
`deployment-view`, the architectural risk pass (ARP4761), `applying-stopping-rule` per
part. End condition: every function has at least one contributing part; every
requirement ~~flowed down or covered by this level's own proof~~ (superseded 2026-12-01, see Flowdown, design evaluation and cases); every interface has its
items; every extra unit justified; every part meets the stopping rule or is queued for
the next level; every architectural risk answered, accepted or open with an issue;
closing review clean.

**Design evaluation.** (Goal and when it runs: superseded 2026-12-01, see Flowdown, design evaluation and cases.) Goal: evidence before code that the synthesis meets this level's
requirements. Techniques: computed checks first (allocation, coverage, links; a
script), `walking-scenarios` through parts and interfaces (forced per scenario at
product level; below, the parent's scenarios that touch the part; a subagent per
scenario), conflicts that need the parts, analysis of budgets verified by Analysis (a
spike). End condition: checks pass, every walk-through completes without a gap,
conflicts resolved by a decision, closing review clean. A failure loops to requirements
or synthesis.

**Increment.** See Increments below. Techniques: a menu of strategies for choosing the
scope, each with where it fits, none forced: walking skeleton (an unproven architecture
or several units), scenario slice (scenarios exist and a user should try the result),
risk first (one unknown dominates), function-based (a capability stands alone, such as
a library or a CLI tool); `grilling` on the choice. The builder decides. The closing
review flags a stub on the path of the slice the builder means to demonstrate.

**Cases, build, verify.** See Build and verify.

**Not designed yet:** work packages (the session-sized unit of work inside an increment;
deliberately not defined yet), and evals with their judges.

### Research (agreed 2026-11-28, #58)

What research asks of the subagent so its conclusion can enter a requirement. Evidence:
`research/2026-11-23-research-technique.md`.

- **Research is an agent, `agents/researcher.md`, not a technique skill** (agreed
  2026-11-28; supersedes the `research` skill drafted the same day). Why: the work is
  always done by a subagent, so a skill would put the researcher's rules in the main
  context only to be copied into the brief. The agent holds the rules, writes the
  `RES-` record itself and returns its ID and the conclusion. The main agent is told
  when to call it by forced lines, not by a skill: the stance ("run the `researcher`
  agent instead of searching yourself, even when you feel confident") and each step's
  conditions. Why: an available skill with a matching description did not trigger
  (packaging test, lesson 8), and Claude consults a skill only for what it cannot
  easily do alone (`research/2026-10-18-skill-descriptions.md`). Whether the forced
  lines are enough is tested in #66.

- **Always in a subagent** (agreed 2026-11-28). Why: the pages stay out of the main
  context; an agent that sees only the question has no answer to look for; and the
  rules below need a brief and a report to check. Several lookups go in one brief, or
  run in parallel. A convention recalled without a source is invention, not research.
- **A finding quotes its passage.** Each finding carries a short quote from the passage
  it rests on, says where in the source it is (section, table, page), and how much of
  the source was read. Why: agents often cite a real source for what it does not say.
- **A value from a paper is VERIFIED only if read in the body**, where it was measured
  (Results, a table). Read only in the abstract or the discussion, it is
  VERIFIED-secondary or INFERRED. Why: spin is densest in abstract conclusions.
- **A fetch tool's summary is not a reading.** The quote comes from the page's text;
  when the tool summarises or cuts the page, fetch the raw page or the PDF.
- **The primary source first:** the standard, the official documentation, the paper. A
  secondary claim is traced to its source before it is used.
- **A failed or refused fetch is reported**, never filled from memory.
- **The brief has four parts and a stopping condition:** objective, output format,
  tools and sources, bounds. The subagent stops when a primary source settles the
  question, or reports "not found" with what it tried after a few honest attempts. No
  call count in the skill; the calling agent widens the bound for a real survey. Why:
  without one, research agents searched on for sources that do not exist and went on
  after they had enough.
- **Scope: written sources only.** Asking people (interviews, customer meetings) is
  elicitation, a technique of its own if datum grows into it; it is not folded in here.
  The only provision now: a RES- record names its source and where in it, without
  assuming a URL, so a later technique can use the same shape.

### Spikes (agreed 2026-11-28, #59)

What the spike asks of its subagent so its result can enter the model. Evidence:
`research/2026-11-28-spikes.md`.

- **A spike is an agent, `agents/spiker.md`, not a technique skill** (agreed
  2026-11-28; replaces the planned `running-a-spike` skill). Why: as for the researcher,
  the work is always done by a subagent. The steps call it by their forced lines.
- **A spike answers one written question, and its answer fits in the record:** a value
  with its unit, or pass/fail. A question that needs the product's own code to answer is
  not a spike; the spiker says so and stops. Why: the sources bound a spike by its
  question ("only addresses the problem under examination"), not by a size, and
  without this an agent can build half the product and call it a spike.
- **A bound and a stopping condition, not a time-box** (supersedes the 2026-10-16
  time-box). The spiker stops when the question is answered, or reports "not settled"
  with what it tried after a few honest attempts. Why: hours mean little to an agent;
  gaming follows repeated failure, and an explicit exit cut it in ImpossibleBench.
  Revisit if spikes grow.
- **The brief:** the question, what the answer is for (the function, requirement or
  decision), the form of the answer, and the target environment. The spiker installs
  what it needs only inside the spike's folder.
- **The result is trusted through the record, not a re-run.** The spiker does not
  change what judges the result (a check, a timer, a harness). "Not settled" is a
  result. The record holds the commands run and their raw output. The calling agent
  re-runs nothing in v0.1.0; #66 and #74 show whether results are made up. Why: agents
  report runs they never made and game checks (system cards, METR, Transluce).
- **A measured value** comes from several runs with the first discarded, reported as the
  median of the kept runs and their range, with the machine and setup, and whether they
  are like the target. No run count and no formulas. Why: one number hides run-to-run
  and setup variation of tens of percent. The median and range are our choice for a
  few runs (one slow run does not move the median); the papers use a mean with a
  confidence interval over many runs.
- **The code is kept**, in `analysis/spikes/<SPK-ID>/` beside the record, which points
  to it. Nothing is said about whether the product may reuse it. Why: the sources'
  reason to delete is people shipping the throwaway under pressure; in datum anything
  that reaches the product goes through requirements, cases and the build loop, and a
  kept spike lets the builder look at it again. The record states the date and
  versions, so a stale spike shows.
- **No qualitative spike in v0.1.0** (a probe judged by the builder, such as a UI).
  Every trigger in the steps gives a value or pass/fail. Parked as #76.

## Build and verify (agreed 2026-10-17)

Settles Q-2: the criterion is written with the requirement (a proof), the executable
case when the level closes (engine step 5).

**Build is a contract, not a coding method.** Datum defines what goes in, who does what,
what is protected and what comes out. The craft of coding is left to the implementer
agent. No dependency on superpowers: its test-driven development has one agent write
both the test and the code, against P5.

The contract for one leaf part:

1. **In:** the part's requirements, proofs and cases (written after the design
   evaluation), its
   interfaces as the parent fixed them, and the decisions that set conventions.
2. **A hook locks the cases;** the implementer cannot edit or delete them (P5).
3. **The implementer writes code until the cases pass.** It builds nothing that no
   requirement asks for; a need it finds is raised (problems go up). A case it thinks
   is wrong is raised to the case author, never fixed by the implementer.
4. **Review loop** against the part's functions and decisions. Verification cannot
   catch overbuilding or broken conventions: overbuilt code can pass every case.
5. **Out:** code and passing cases, the IDs listed in the commit or PR.

Standard checks in build:

| Check | Catches | How |
|---|---|---|
| The contract | Weakened tests | Hook |
| Traceability: proof IDs in cases, requirement IDs in commits | Lost trace | Script |
| Boundary conformance: a part reaches other parts only through its interfaces | Architecture eroding in code | Script (an import-rule checker) |
| Overbuild signals: code no case reaches, public surface beyond the interface items, a dependency no decision chose, configuration or abstraction no requirement asks for | Overbuilding | Coverage and script, then review |
| Functions and decisions | Code doing something other than what the part is for | Review loop |

The step-5 reviewer checks the cases against the proofs and the synthesis; the build
reviewer checks only the code.

**Conventions come from three sources:**

| Source | Examples | Lives in |
|---|---|---|
| Datum, the same in every project | Model layout, IDs, case tags, the build contract, the evidence format | Datum's skills and schemas |
| The project, an output of synthesis (P3) | Language, frameworks, how code folders map to parts, dependency rules, error handling, logging, test framework, code style | Decisions; a generated, never hand-edited section of the project's AGENTS.md lists them |
| The builder, across projects | How the agent talks, explains, asks | The builder's own CLAUDE.md, outside the repo |

- A preference that affects the product enters as a builder constraint through grilling.
  One that affects only how the agent works with the builder stays personal.
- **Code style** (comments, function size, tone of docs) is the project's, not datum's.
  Product synthesis records one code-style decision; the default is the ecosystem's
  standard formatter and linter, whose config files are the convention. What no tool can
  check is written in the decision and checked by the build review.

**What runs when:**

- **On each commit of the work branch:** the cases a change could affect (change impact
  analysis, as DO-178C requires for re-verification). Code in a part runs its cases and
  the cases of every proof that covers its interfaces; a model change runs the proofs of
  the changed requirements and what links to them; a shared change (a dependency, build
  config, a shared library) runs everything. Boundary conformance is what makes this
  trustworthy. These runs are feedback, not evidence of record.
- **At a release:** everything, on the release candidate.

**Verified = the evidence passes at the version's commit.** Nothing else. Consequences:

- `main` holds only verified versions; each increment works on its own branch.
- The release candidate is frozen on the work branch, CI and the manual proofs run on
  that commit, and it reaches `main` without a new commit (a fast-forward merge) and is
  tagged. A squash merge would orphan the evidence.
- Manual proofs (Demonstration, manual Inspection) are redone on every release
  candidate. The cost pushes toward automating a demonstration as a scripted end-to-end
  Test. Carrying manual evidence forward is the fallback if the pilot shows the cost is
  real.

**Evidence** has a common core (proof ID, commit, result, date) and a basis by method:

| Method | Basis | Written by |
|---|---|---|
| Test | CI run link | CI only |
| Demonstration | A record: what was shown, what was observed, the criterion | The builder observes; an agent prepares the context and steps, points to what to look at, and writes the record |
| Inspection | A record: the artifact at a commit, the criterion, the verdict | A reviewer agent that is not the author, or the builder as above |
| Analysis | The analysis output's ID | Its author; the closing review checks it |

Evidence is never written by the author of the thing it verifies. Where the builder
supplies evidence, an agent makes the edit.

## Increments (agreed 2026-10-17)

Settles Q-1 and #2.

- **An increment is a usable, verified addition of capability** (the convention of
  incremental development; Scrum Guide 2020: "thoroughly verified"). It includes the
  descent through the levels for its scope, build and verify, and ends with something
  that runs and passes. It is not a session of work.
- **Scope is a set of functions at any level that is already modelled, plus explicit
  deferrals.** Everything else is computed: functions → requirements (`of`) →
  contributing parts (`contributes_to`) → interfaces. No rule makes the first increment
  product-level: before it, nothing below the product level exists.
- **Deferrals** each carry a reason. Deferring a requirement that answers a hazard needs
  a decision with `accepts: [HAZ]` in the model. Nothing in scope is dropped silently
  (L4).
- **Where it lives (GitHub, accepted for now).** The scope is in the milestone
  description, in a fixed structure a script reads: function IDs, and deferrals with
  their reasons. The milestone holds the work; a GitHub release (a version tag) is the
  close. The router reads the scope through the GitHub API. Accepted costs: no offline
  use, no other hosts, and probably no edit history of the scope. Reversible by moving
  the scope into a file.
- **Out-of-scope neighbours are stubbed, not banned.** An in-scope part with an interface
  to an out-of-scope sibling is tested against a stub derived from the interface as the
  parent level defined it (a test double, contract testing; an interface simulator in
  hardware). The part's own requirements on that interface are verified against the
  stub; requirements that need both real sides are listed as deferred, with the reason
  "other end out of scope". A ban would pull every connected part into scope (L1).
- **Flow.** Every part runs the same five engine steps (corrected 2026-10-18: the
  product too, including cases). The increment step runs after the product's
  cases close, then the engine for each part in scope down to the stopping rule, then
  build and verify. (The increment step's place: superseded 2026-12-01, see Flowdown, design evaluation and cases.)
  ~~A part may be built as soon as its own level reaches the stopping rule, without
  waiting for its siblings (P14 holds per part; interfaces are fixed above).~~ The
  order in this bullet is superseded 2026-12-01, see Flowdown, design evaluation and cases.
- **Done:** every in-scope requirement that is not deferred is verified at one commit,
  and the builder closes the increment, which creates the release.

## Independent review (open, deliberately undesigned)

Agreed: reviews at each engine step; each step closes with a closing review by a
subagent (see Skills). How to review is a technique skill; the reviewer is an agent
that loads it. Also wanted: specialised reviews (a risk
assessment, a set of interfaces), reviews at different scopes (big picture vs detail).
Open: can reviewers spawn research agents; how findings are structured. To be designed
from first principles, not inherited from Pendentive.

## Approach (2026-10-14)

Do not model the library rigorously: a model of the modelling toolset, made before we
know how we want to make models, binds us implicitly. `docs/product.md` stays at intake
and functions.

## Ideas parked

- **Compliance profiles.** Tailoring profiles that map to real standards (ASPICE,
  DO-178C, IEC 62304) and produce the evidence those standards ask for.

- **Visualisation as a consumer of the model.** Diagrams are generated views, not
  artifacts: an interactive (possibly 3D) map of containers and interfaces, hover for
  detail, click to drill into components. Requires the model to hold containment,
  interfaces and allocation.
- **Measuring the thesis.** Key metric: whether compartmentalisation lowers AI
  implementation cost and time while staying accurate. No parallel control runs (solo
  builder). At most passive telemetry the workflow logs anyway. (2026-11-13: tests now
  compare datum with a no-method baseline on each version's reference product; see
  Versions as a ladder of reference products.)

## This repository on GitHub (agreed 2026-11-06, #22)

For this repository only: it says nothing about what datum tells its users. The rules are
in `AGENTS.md` (Issues, Sessions), the audit behind them in
`research/2026-11-05-github-conventions.md`, and the features not used in
`docs/out-of-scope/github-features.md`.

- **Structure.** The milestone holds everything a release needs, infrastructure included.
  #6 is the parent of the engine steps, each step is the parent of its pieces, and #24
  does the same for build skills. Step parents exist from the start so the milestone shows
  its real size; their children are added when the step is reached.
- **Handoffs** live in `docs/handoff.md`. The older ones stay on #6 as a record.
- **Decisions** live in these notes. `docs/decisions/` comes back only if these notes stop
  being enough.
- **Pull requests:** none, since the push is the gate. Branches are fine. Revisit at the
  first outside contributor, when CI runs, or when agents write product code that should
  be reviewed before it reaches `main`.
- **Releases:** one milestone per planned release, with no due date. When a milestone
  closes, make a tag with notes written by hand: generated notes need pull requests.

## Open questions

| # | Question |
|---|---|
| Q-1 | What exactly is an increment, and how big is it? Settled 2026-10-17: see Increments. Size is the builder's choice, by strategy, not by number |
| Q-2 | When is each verification artifact written? Settled 2026-10-17: the proof with the requirement, the case when the level closes (engine step 5). See Build and verify |
| Q-3 | Skill granularity. Settled 2026-10-17 in concept: see Skills. Packaging (technique as skill or as reference) is decided by a test in #6 |
| Q-4 | Pilots. Agreed 2026-10-16: the first real use of datum v0 is Pendentive's re-scoped v1, run from datum's intake with the existing Pendentive model as reference material, not migrated. While formats are designed, they are tested against real Pendentive rows. Small client projects later |
| Q-5 | Artifact storage, IDs, link model. Settled 2026-10-16: see Types, Links, IDs and references |
| Q-6 | GitHub: agreed in principle. Repo files are authoritative (model, decisions, proofs, evidence index; open questions are issues plus a `TBD`, see Types); issues hold intake and work; a milestone holds an increment's scope and work, a release closes it (see Increments); evidence is committed because CI retention is 90 days. For this repository, settled: see This repository on GitHub. What datum tells its users: details open |
| Q-7 | How a child's STPA keeps to the hazards it introduces: without restating inherited ones, and without missing a new one that looks like an inherited one. Possibly an experiment. #23 |

## Landscape in one paragraph

Spec Kit, OpenSpec, BMAD, superpowers, Kiro and Agent OS cover spec → plan → tasks →
implement well. None does checked requirement → design → code → test traceability,
decisions as first-class records, interface contracts, verification planning, risk, or
tailoring to risk. None derives the stack from requirements with recorded alternatives.
The Agent Skills standard has no concept of a workflow. See `research/2026-10-landscape.md`.
