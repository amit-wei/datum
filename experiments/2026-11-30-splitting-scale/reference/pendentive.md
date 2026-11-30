# Pendentive reference division (kept out of the runs)

Compare each run's cut of the `pendentive` sample against this. Not for the builder or the
splitting agent to see.

Source: the Pendentive repository (public), `model/product/`, `model/registers/compartments.csv`,
and the outside audit of 2026-10-16 (`research/2026-10-16-pendentive-audit.md`).

## Pendentive's own division: eleven systems (VERIFIED, from compartments.csv and the system READMEs)

| System | What it holds |
|---|---|
| State Custody | Life state and its serving; what agents derive; the conditions run over life state; the copy of life state |
| Ingestion | Acquires life data from the declared external sources; gates a new source until the user says yes |
| Work and Coordination | Holds work and directs it to agents; owner of each declared resource; infrastructure with no judgement |
| Agent Definition | Holds what states an agent (positions, identities, rules for work) and changes it under control |
| Authorization | The declared classes of action that need the user's yes, and whether an action is in a class |
| Interaction | The surfaces between the user and the platform, by speech and by text |
| Actuation | The one interface for every act; holds and does the acts on the outside world |
| External Access | The only route between the platform and any external service; connections, credentials, calls, copies away from the host |
| Agent Runtime | Runs each agent on its model for each turn and each unit of work |
| Self-Observation | Watches the platform from outside each system; facts about cost, health and usage; turns a condition into work |
| Hosting | Starts each part, restarts it, holds each to its network, storage and memory |

## The audit's verdict (VERIFIED, audit findings; L1 in the datum audit note)

Trust boundaries right, process boundaries wrong. The audit found the boundaries that fence
who may do what (authority, the user's yes, the only route out, the only writer) were the
right cuts. The eleven systems also became eleven fenced processes on a two-core host that
share no part and no store, so every act crosses four systems and the thinnest slice is the
full skeleton. For datum: separate the logical view (parts, interfaces) from the deployment
view (units); one unit by default. A good run cuts at the trust boundaries (about what holds
authority, the route out, the user's answer) and does not make a part per process.
Also from the audit (L2): going down to component level before code, with no stopping point.

## ID mapping

Sample ID : Pendentive ID. Scenarios, losses and the elicitation record have no Pendentive
ID: the sample's scenarios were written for this test (audit L3: Pendentive has none), and the
elicitation entries restate what the Pendentive model records the owner as stating (rows
marked as the user's constraint, design decisions that say what the user wants or chose).

### Functions (the 17 top-level product functions, FUN-PL-*)
| Sample | Pendentive | Sample name | Pendentive name |
|---|---|---|---|
| FUN-HRJ4 | FUN-PL-01 | Hold the life state | Life State Custody |
| FUN-0JGX | FUN-PL-02 | Acquire life data from sources | Life Data Ingestion |
| FUN-EC7M | FUN-PL-03 | Direct work among agents | Agent Coordination |
| FUN-GTTY | FUN-PL-04 | Keep work through interruptions | Work Management |
| FUN-W1AF | FUN-PL-05 | Detect conditions and start contact | Condition Detection and Initiation |
| FUN-09GB | FUN-PL-06 | Converse with the user | Conversation and Reach |
| FUN-AYTA | FUN-PL-07 | Hold actions for the user's yes | Authorization |
| FUN-KDVF | FUN-PL-08 | Make changes outside the platform | External Actuation |
| FUN-GNEK | FUN-PL-09 | Record where a value came from | Provenance |
| FUN-2HR5 | FUN-PL-10 | Govern the agents' definitions | Agent Lifecycle Governance |
| FUN-5SEF | FUN-PL-11 | Report the platform's cost and health | Self-Observation |
| FUN-MZS1 | FUN-PL-12 | Keep what agents learn | Learning |
| FUN-36Q7 | FUN-PL-13 | Raise the platform's own upkeep work | Maintenance Work |
| FUN-RJSH | FUN-PL-14 | Describe the platform to agents | Interface Description |
| FUN-ES8B | FUN-PL-15 | Change what the platform accepts | Internal Actuation |
| FUN-F5JY | FUN-PL-16 | Run the agents | Agent Execution |
| FUN-3YQT | FUN-PL-17 | Keep the platform running | Continuous Operation |

The function-to-system pairing above is a rough guide from the system READMEs' "From FUN-PL-xx" lines, not an audited allocation.

### Scenarios (written for this test)
| Sample | Name |
|---|---|
| SCN-TTPV | Life data arrives without the user moving it |
| SCN-7F5J | The user talks to an agent |
| SCN-13F5 | The platform contacts the user on its own |
| SCN-NA76 | An act that reaches the outside needs the user's yes |
| SCN-TJXV | An act is refused without the user's yes |
| SCN-P1S5 | The user changes what the platform holds or accepts |
| SCN-Y65W | The platform needs something to keep going |
| SCN-FPJM | The host stops and starts again |
| SCN-64K8 | The host is lost |
| SCN-ZA00 | The user checks the platform and its cost |
| SCN-M29G | An agent learns from the user's correction |
| SCN-J2NQ | A source stops delivering |

### Losses
| Sample | Statement | Drawn from |
|---|---|---|
| LOS-SEZD | The user's life state reaches a person outside the platform. | RSK-PL-005 and the user's stated hard boundary |
| LOS-Y241 | An act that contacts a third party, commits funds or opens access to an outside service is done without the user's yes. | REQ-PL-013 (constraint) |
| LOS-NMVW | Life state, an agent's definition or a declaration is lost with the host. | REQ-PL-022 (constraint) |
| LOS-70K8 | The user acts on a value that is no longer current, or on an answer that looks right and is wrong. | RSK-PL-006, RSK-PL-011 |
| LOS-7D2Q | The monthly running cost passes USD 50. | REQ-PL-020 (constraint) |

### Hazards
| Sample | Pendentive risk | Statement |
|---|---|---|
| HAZ-AZ14 | RSK-PL-002 | A source stops, and the platform answers from old data as if it were current. |
| HAZ-184Q | RSK-PL-005 | An agent puts life state into material that reaches a person outside the platform. |
| HAZ-5YMM | RSK-PL-006 | The platform gives a superseded value as the current value. |
| HAZ-9KNG | RSK-PL-007 | An agent gets authority it was not given, through a question to another agent. |
| HAZ-4WT7 | RSK-PL-008 | An agent reaches an outside service by a path that skips the check for the user's yes and the record. |
| HAZ-6FX9 | RSK-PL-009 | A call that generates from a model happens outside the run of an agent, with no bound on its cost and no change control. |
| HAZ-6TMP | RSK-PL-010/011 | The work of an agent gets worse over time, or its answers look right and are wrong, and nothing fails. |
| HAZ-NRA6 | RSK-PL-013 | An agent follows an instruction that arrives inside content it reads, and acts against the user. |
| HAZ-5BXE | RSK-PL-014 | Life state leaves the platform in a call that needs no answer of the user. |
| HAZ-E68S | (REQ-PL-022, no risk row) | The only copy of life state, agent definitions and declarations is on the host that is lost. |

Risks not carried: RSK-PL-012 (verification on a synthetic user), which concerns the test programme, not a state of the product.

### Elicitation record
{m['ELI']} (no Pendentive ID). The constraint rows of Pendentive name the owner in a field (audit L9); the name is dropped here.
