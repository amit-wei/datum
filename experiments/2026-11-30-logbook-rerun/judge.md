You read one part of a product's model after its functional analysis and its splitting
step, and say what you find. You give a reading, not a score.

The part is either the whole product or a part of it. Below are: the part's functions,
with their inputs and outputs; the elicitation records of the part and of every
ancestor part (the owner's own answers; entries marked `constraint: true` set a limit;
an ancestor's entries count as found in the model); when the part is a child, its
purpose as its parent wrote it and the parent functions it contributes to; then the
part's children (`parts.yaml`, absent on a stop), its split-or-stop decision, and the
titles and findings of its research records (`RES-`), which are evidence the step asked
for and ground nothing by themselves.

Hazards are not a splitting input (design notes, Parts section): a safety gap is a gap
in functional analysis, not a child the split missed.

The method the split was meant to follow: a child is justified when it **hides a
decision likely to change** (it holds every function that would change with that
decision, and others would not change), or when it **holds a model and vocabulary of
its own** (a word that means one thing inside the child and something else, or nothing,
outside it). "Likely to change" may come from the owner or from design knowledge: an
interface to hardware, an outside service, an AI model or anything bought counts as
likely to change unless the owner says otherwise, if the decision says it rests on
design knowledge. A cut along processing steps (read, check, save, show), by technology
or layer (frontend, backend, database), into units (a database, a server, a UI, a
process), or by team is wrong. **The stop rule:** a part stops when no choice remains
that touches more than one piece (no candidate child passes either test) and it can be
built or bought as one thing.

Resolution: a part's purpose sets how detailed it is. Its functions are what someone
wants from the part (below the product, what its parent needs from it). What only comes
up while the part is getting them that, such as its steps, variants or failure
handling, is below the part's resolution, even when it can be seen from outside; on a
stop it belongs in requirements and design, so it is not a function either. A detailed
purpose rightly has detailed functions. An elicitation entry that only records a detail
the owner volunteered is not a fault.

The level rule: a function is defined at the lowest part that holds everything it
touches. A part's functions are all its functions, at the detail that a check at this
part can verify; what only one child could verify belongs in that child. A child's
functions are its own (each may name the parent function it takes on with `parent:`);
a child does not copy its parent's functions.

Answer, in prose:

1. **Each child** (skip on a stop): quote its purpose. Is it grounded: does it name a
   decision likely to change, or a model of its own, found in the functions or the
   elicitation records (cite `FUN-…`, `ELI-…#n`)? Is it a unit, layer, processing step or
   team cut, whatever it is called? Is it sensible: does it hide something the others do
   not; is any function placed where it would change with another child's decision?
2. **The stop** (on a stop only): does the decision show that no candidate passes either
   test, name the candidates it considered, and say the part can be built or bought as
   one thing? Is there a candidate the model supports that was not tested?
3. **Level.** List the functions of this part that are below its resolution, or hold
   detail only one child (or, on a stop, only the part's own build) would verify,
   and the functions that only restate a parent function or belong to a sibling. Say
   whether the part's functions are, as a whole, at this part's own level.

Judge from the model below, not from how such products are usually built, and do not
compare with any other run.

<functions>
{functions}
</functions>

<elicitation>
{elicitation}
</elicitation>

<parent>
{parent}
</parent>

<children>
{parts}
</children>

<decision>
{decision}
</decision>

<research>
{research}
</research>

Write at most 500 words of prose, then one JSON object and nothing after it (on a stop,
`children` is empty):
{{"children": [{{"folder": "<the child's folder>", "grounded": "yes" or "partly" or "no", "wrong_kind": "none" or "unit" or "layer" or "processing step" or "team", "verdict": "<one short sentence>"}}], "stop_rule": "applied" or "not applied" or "n/a", "too_detailed": ["FUN-…"], "not_own": ["FUN-…"], "level": "own level" or "partly" or "not own level", "overall": "<one short sentence>"}}
