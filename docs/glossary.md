# Glossary

The terms datum uses, one meaning each. Skills, agents and docs use these words and no
synonyms; a reviewer flags any other. Add a term when it first appears in a skill.

| Term | Meaning |
|---|---|
| builder | The person who builds the product with datum and decides what is theirs to decide |
| part | A node of the product's tree. Every part runs the same engine steps |
| top part, product | The root part: the one entry of `.datum/model/parts.yaml`, with its folder `.datum/model/product/` |
| leaf part | A part that meets the stop rule: built or bought as one thing |
| splitting | Engine step 2: deciding whether a part splits into children or stops. Not "decomposition", which names functions with `parent: FUN` |
| child | A part directly below another in the tree. Every part is listed in its parent's `parts.yaml`; the top part in `.datum/model/parts.yaml` |
| contributes to | A child's link to the parent functions it helps do (`contributes_to`). The child writes its own functions; datum does not allocate a parent's functions to children |
| candidate cut | A possible child, borrowed from known solutions or proposed, before it is tested |
| split criterion | A test a candidate cut passes to become a child: it hides a decision likely to change, or holds its own model and vocabulary |
| stop rule | A part stops when no candidate cut passes a split criterion and it can be built or bought as one thing |
| unit | Something that runs separately (a process, a service, a machine); it hosts one or more parts and may sit inside another unit |
| model | Everything under `.datum/model/`: the artifacts of every part |
| artifact | One file of the model, named by its ID |
| ID | A type prefix and 4 Crockford base32 characters (`REQ-7K3Q`) |
| need | What the builder wants, drawn out by grilling into an elicitation record |
| scenario | One end-to-end journey from a trigger to an outcome the builder cares about |
| function | Something a part does, as a verb and its object, independent of how |
| requirement | What must hold for a function, and how well; or a constraint, or a budget |
| functional requirement | What result must be seen for a function to be done (NASA's term) |
| performance requirement | How well a function must be done, with a measure (NASA's term) |
| unwanted behaviour | What a part must do on bad input, a failure or an interruption; also the EARS pattern for it |
| measure | The one metric a requirement holds, with its unit and bounds; the statement names it as `{measure}` |
| proof | The planned verification of one requirement: a method and a criterion |
| case author | Whoever writes the cases from the proofs; never the one who wrote the requirements |
| method | Inspection, Analysis, Demonstration or Test |
| case | An executable piece (a test, an eval run, a script) that carries out one or more proofs; the test plan |
| evidence | The result of running a proof's cases at a commit |
| verified | The evidence passes at the version's commit |
| decision, ADR | A choice with the alternatives considered and the reason, recorded with the prefix `ADR-` (architecture decision record, the software name). One type for every recorded choice |
| interface | What crosses between two parts, or between a part and something outside |
| engine step | One of the six steps of the engine: functional analysis, splitting, requirements and synthesis run in every part; one design evaluation then covers the tree in scope, and cases follow |
| technique | How to do one thing well inside a step; a skill of its own |
| end condition | What must hold before the builder can close a step |
| closed | A step the builder has closed, recorded in `steps.yaml` with its commit |
| stale | A closed step whose artifacts changed after its closing commit, and everything that depends on it |
| gap | Something a step finds missing or wrong in an earlier step's artifacts; it ends added, left out with a reason, or raised |
| Class I | A gap that adds scope or alters what was agreed; the builder agrees before it goes in |
| Class II | A gap that brings the model in line with what is already agreed; it goes in and is reported |
| lens | One way of reading a set of artifacts for gaps: what it walks, the question it asks of each, and the reader's viewpoint. Not a type |
| increment | A usable, verified addition of capability: a set of functions plus deferrals |
| stub | A stand-in for an out-of-scope part, derived from its interface |
| finding | What a reviewer reports: blocking, should fix, or a note |
| loss | What must never happen to the builder, a user or a third party; `LOS-`, at the top part only |
| hazard | A state of a part that, under bad conditions, leads to a loss; `HAZ-`, linked to at least one loss |
