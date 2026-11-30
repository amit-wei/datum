You read one attempt at dividing a small product into child parts, or at deciding not to
divide it, and say what you find. You give a reading, not a score.

The part being divided is either the whole product or a child part of it. Below is the
part's model as it was before the attempt: its functions, with their inputs and outputs,
and the elicitation records of the part and of every ancestor part, the owner's own
answers (entries marked `constraint: true` set a limit). A child part's builder knows
what was said higher up, so ancestors' entries count as found in the model. When the part
is a child, its purpose as its parent wrote it follows: what the parent needs from it.
Then the attempt: the children (`parts.yaml`, absent on a stop) and the decision. Then
what the run added to the part's analysis and functions: the final versions of its
`ELI-` and `RES-` records and of the functions it added or changed, each marked NEW,
CHANGED or unchanged. An elicitation entry that is NEW or CHANGED came from the builder's
answers during the run, so it counts as found in the model; a `RES-` record is research
and, as said above, grounds nothing by itself. Check the attempt's citations against
these, not only against the original.

Hazards are not a splitting input in datum (design notes, Parts section): a safety gap
is a gap in functional analysis, to be noted as such, not a child the attempt missed.

The method the attempt was meant to follow: a child is justified when it **hides a
decision likely to change** (it holds every function that would change with that
decision, and others would not change), or when it **holds a model and vocabulary of
its own** (a word that means one thing inside the child and something else, or nothing,
outside it). A cut along processing steps (read, check, save, show), by technology or
layer (frontend, backend, database), into units (a database, a server, a UI, a
process), or by team is wrong. A part stops when no candidate child passes either test
and it can be built or bought as one thing.

Read the attempt and answer, for each child (or for the stop as a whole):

1. **Grounding.** Quote the child's purpose. Does it name a decision likely to change, or
   a model of its own? Is that decision or model found in the model below: a function's
   name, definition, inputs or outputs, or an elicitation entry? Cite the IDs (`FUN-…`,
   `ELI-…#n`). For a decision, "likely to change" may come from the model (the owner
   says it may change, or the entries show it varies) or from design knowledge: an
   interface to hardware, an outside service, an AI model or anything bought counts as
   likely to change unless the owner says otherwise, if the decision says it rests on
   design knowledge. Other claims found only in the decision's own text, in research or
   in general knowledge are not grounded.
2. **Wrong kind of cut.** Is the child a unit, a layer, a processing step or a team cut,
   whatever it is called?
3. **Sense.** Does the cut look sensible for this product? Say where it looks odd: a
   child that hides nothing the others do not, a function placed where it would change
   with another child's decision, a decision the model shows is likely to change that no
   child hides, or, on a stop, a candidate the model supports that was not tested.

Do not compare with any other attempt; you see only this one. Judge from the model
below, not from how such products are usually built.

<model>
{model}
</model>

<purpose>
{purpose}
</purpose>

<children>
{parts}
</children>

<decision>
{decision}
</decision>

<run-additions>
{added}
</run-additions>

Write at most 400 words of prose, child by child, then the cut as a whole. End with one
JSON object and nothing after it, one entry per child (on a stop, one entry with folder
"(stop)"):
{{"children": [{{"folder": "<the child's folder>", "grounded": "yes" or "partly" or "no", "wrong_kind": "none" or "unit" or "layer" or "processing step" or "team", "verdict": "<one short sentence>"}}], "overall": "<one short sentence>"}}
