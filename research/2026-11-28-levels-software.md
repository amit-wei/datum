# How software practice bounds a level (2026-11-28)

Question (#78): in software practice, (1) is a system split into parts before its
functions and requirements are detailed; (2) how deep does a level's content go; (3) what
bounds a software part and when does splitting stop; (4) how does a first increment
relate to the split? Asked for software specifically: hardware SE sources count only
where they speak about software.

Method: two subagents on Sonnet, each told to follow `agents/researcher.md` word for word
(the `researcher` type is not registered in a session of this repository). Run A (Q1, Q2)
wrote RES-FP21 with 20 findings; run B (Q3, Q4) wrote RES-6JBW with 19. The records are
not kept in the repository; this summary keeps their findings, sources and labels.

Labels: **VERIFIED** = read in a primary source (named). **VERIFIED-secondary** = only a
secondary source or a relayed quote was seen. **INFERRED** = reasoning. Quotes are short.

## Summary

1. **Requirements and architecture alternate a level at a time; no source says detail
   first.** Coarse requirements, then a split with allocation, then detailed requirements
   per part, repeated. Twin Peaks, the FAA handbook, SEBoK, ECSS-E-ST-40C, NASA and
   Boehm's ICSM agree. (§1)
2. **What triggers the split is the requirements that shape the structure, not a
   count.** SEI ADD selects only the architecturally significant requirements of the
   element being designed. No source gives a threshold. (§1)
3. **A level holds what is allocated; the owning part adds its own detail.** The upper
   level holds functions, performance, quality and constraints for the part; the part
   adds data, interfaces, internal behaviour and derived requirements. The FAA handbook:
   keep high-level requirements "really high level"; do not pull details up "to be
   thorough". (§2)
4. **A part hides a decision likely to change, or holds one model.** Parnas cuts by
   design decisions likely to change; Evans by where one model and one vocabulary hold;
   ADD by risk. Team boundaries (Conway) add no cut for one builder. (§3)
5. **No source gives a stop rule.** ADD stops when the architecturally significant
   requirements are met; Evans warns that ever-smaller parts lose integration. datum's
   three draft stop rules have no counterpart in the sources. (§3)
6. **A first increment runs thin, end to end, through the parts it needs.** Walking
   skeleton and Use-Case 2.0 slices; a narrow slice leaves some parts untouched, which
   defers them in effect. No source says to cut the MVP before the split. (§4)

## 1. Order

- **Twin Peaks.** Requirements and architecture are developed "more or less concurrently,
  and rightly so"; candidate architectures constrain which requirements can be met, and
  the requirements chosen shape the architecture. Both are refined "progressively more
  detailed". VERIFIED: Nuseibeh, STRAW'01 position paper
  (cin.ufpe.br/~straw01/epapers/paper05), full text. The IEEE Computer 2001 article
  could not be fetched.
- **FAA Requirements Engineering Management Handbook** (DOT/FAA/AR-08/32, 2009, for
  software-intensive airborne systems). For large systems detailed requirements cannot
  usually be stated independent of architecture: high-level requirements, the next level
  of design, then detailed requirements per component, repeated. "The process of
  requirements specification is interleaved with developing the system architecture."
  VERIFIED, chapter 1.
- **SEBoK** (Software Engineering in the SE Life Cycle). Software requirements and
  architecture run "alongside system requirements and architecture processes";
  middle-out is the most common approach. VERIFIED.
- **ECSS-E-ST-40C** (2009 edition). The customer's requirements baseline comes first; the
  supplier then produces the technical specification and the preliminary architecture in
  one process, closed by the PDR. VERIFIED, clauses 4, 5.2, 5.4 (read from the official
  .doc; the 2025 Rev.1 was not read).
- **NASA Software Engineering Handbook, SWE-050.** Systems engineers allocate system
  requirements to the software subsystem; software engineers then write its
  requirements; decomposition and allocation continue "until a complete set of design-to
  requirements is achieved". VERIFIED.
- **Boehm's ICSM.** Concurrent requirements and architecture definition; how much
  architecting is done up front is chosen by risk and project type, and may be combined
  or skipped. VERIFIED-secondary (NDIA 2009 slides; the book was not obtained).
- **Trigger.** SEI ADD: pick an element, "identify and prioritize the relevant ASRs that
  are most important for the selected component", sketch, repeat. Architecturally
  significant requirements are functional requirements, quality attributes and
  constraints. VERIFIED: ADD fact sheet (SEI 2018) and ADD 2.0 (CMU/SEI-2006-TR-023).

## 2. Depth per level

- **ECSS draws the line by owner and content.** The requirements baseline ("system
  requirements allocated to software") holds functions and performance, operations,
  security, quality, real-time and HMI requirements. The technical specification adds
  data definition, external interfaces, budgets, reliability and maintainability,
  derived requirements and a logical model. Design-driving requirements and
  implementation constraints are allowed, but listed as such. VERIFIED, 5.2.2.1, 5.4.2.
- **DO-178B/C.** High-level requirements are written from system requirements and the
  system architecture; low-level requirements are detailed enough that "source code can
  be directly implemented without further information". VERIFIED, as quoted in the FAA
  handbook; DO-178C itself not seen. One merged level needs justification
  (VERIFIED-secondary: FAA DO-178B/C Differences Tool); CAST-15 argues against merging
  because of traceability and verification gaps (VERIFIED-secondary, via Wikipedia).
- **The "too much detail" rule.** FAA handbook 2.5.6, "Provide high-level requirements
  that are really high level": "care should be taken to not pull up details from the
  lower-level functions into the high-level functions in an effort to be thorough and
  precise". That defeats the functional architecture and adds ambiguity or duplication.
  State what, not how, though that is "a surprisingly large amount of information".
  Design decisions that change external behaviour are flagged as derived requirements
  and fed back up. VERIFIED.
- **Not found:** a count or size limit per level; the number of levels (DO-178 has two
  software levels, ECSS two documents, NASA any depth). ISO/IEC/IEEE 15288, 12207 and
  29148 were not read (paywalled); 29148's stakeholder, system and software levels stay
  unanswered.

## 3. What bounds a part

- **Parnas 1972** (CACM 15(12)). Do not cut along processing steps. Begin with "a list of
  difficult design decisions or design decisions which are likely to change. Each module
  is then designed to hide such a decision from the others." Judge a cut by
  changeability, independent development and comprehensibility; good interfaces are
  function names and parameter types. No stop rule. VERIFIED, full text.
- **Evans, DDD Reference (2015).** A bounded context is where one model and one language
  apply; set boundaries by team, by use within parts of the application, and by code
  bases and schemas. Against over-splitting: "breaking down the system into
  ever-smaller contexts eventually loses a valuable level of integration and coherency".
  Each boundary needs a named relationship (a context map). VERIFIED.
- **SEI ADD 2.0.** Decompose one element at a time, driven by quality attributes,
  functions and constraints, "repeated until all architecturally significant requirements
  are met". The next element is chosen on risk and difficulty, build or buy,
  subsetability for increments, and organisation. Every parent requirement must be
  allocated to a child. VERIFIED.
- **Conway 1968; Bass, Clements, Kazman 7.3.** Structure copies the designers'
  communication structure; modules are allocated to teams once the first levels are
  stable. VERIFIED (Conway, author's site); VERIFIED-secondary (Bass, university copy).
- **ISO 15288:2023, 42010:2022.** Processes apply recursively to system elements; no life
  cycle is prescribed. The 15-page samples read gave no boundary criteria. VERIFIED,
  samples only.
- **Against datum's draft rule** (INFERRED). "More than one reason to change" matches
  Parnas; "isolate a high-severity risk" matches ADD; "different technologies" fits Evans,
  whose main criterion, one model and one language, the draft does not name. The stop
  rules (one function, component tests alone, no new interface) have no counterpart.

## 4. First increment and the split

- **Walking skeleton** (Cockburn). "A tiny implementation of the system that performs a
  small end-to-end function. It need not use the final architecture, but it should link
  together the main architectural components." VERIFIED (2017 Internet Archive copy).
- **Use-Case 2.0** (Jacobson, Spence, Bittner 2011). Build in slices cut end to end
  through a use case, starting with "the most central slice"; before taking a slice,
  check whether it needs new system elements. VERIFIED-secondary (third-party copy).
- **ICSM.** Architecture settles first; the next increment is rebaselined while the
  current one is built. VERIFIED (INCOSE 2010 paper, NDIA 2009 slides).
- **ISO/IEC 29110 Basic profile.** One application by one project team of up to 25
  people; it includes architectural and detailed design. Nothing on increments or
  one-person tailoring was seen. VERIFIED-secondary (4-page preview and a paper).
- **Implication** (INFERRED). Slices touch the parts they need and defer depth; ICSM and
  ADD treat increment planning as an input to the split. None says the MVP is cut first
  and whole parts deferred.

## Choices the sources leave open

- When to split: no threshold; ADD says "the ASRs for the element", ICSM says by risk.
- How far to split: no structural or numeric stop rule.
- Whether a design-dictating requirement is forbidden or only declared (ECSS and DO-178C
  accept it declared).
- Which wins when Parnas's change criterion and Evans's model criterion disagree.
- Whether the first increment is chosen before or after the split.

## Fetches that failed

Twin Peaks (IEEE Computer, three copies); the ECSS landing page; CAST-15 (removed by the
FAA); DTIC copies of ADD 2006 and the ICSM papers; NASA SWE-051 (JavaScript page);
Cockburn's current URLs; Jacobson's ebook and ACM Queue; iso.org previews; the ISO 29110
public zips. Never read: ISO/IEC/IEEE 15288, 12207, 29148 and 42010 body text; DO-178C;
the ICSM book; Evans's 2003 book.
