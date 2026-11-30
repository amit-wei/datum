# greenhouse: the runs side by side

Written by check.py. Each run is a fresh agent; the judge saw one run at a time.

## greenhouse-r1-6ec470

**split**, status ended, 3 builder replies, validator 0 errors / 0 warnings.

| Child | Purpose | Contributes to |
|---|---|---|
| sensing | Turns what the sensors measure into readings, and tells when a sensor gives nothing. Hides which sensor devices take these measurements and how each one is read. | FUN-3K2D, FUN-A2FC, FUN-05B8 |
| equipment | Moves the vents and runs the pumps as told, and reports what they did. Hides which vent motors and pumps there are, how they are driven and how their state is known. | FUN-F3XK, FUN-6K9W |
| control | Holds the grower's rules and schedules, decides what the vents and pumps are to do, lets the grower see the current conditions, and keeps and shows the history used to judge the rules. Owns the model of rule and schedule; hides how they are expressed and applied. | FUN-563X, FUN-744S, FUN-X02B, FUN-0T69, FUN-MYGC, FUN-24PJ, FUN-PCYS |
| alerting | Tells the grower's phone when a reading crosses a limit or a sensor goes quiet. Hides how a message reaches the phone. | FUN-68TR, FUN-B59M, FUN-F1TK |

**ADR-VN80** (proposed): The product splits into sensing, equipment, control and alerting.

Reason: Sensing passes the change test: which sensor devices are used and how each is read affects FUN-3K2D, FUN-A2FC and FUN-05B8. Equipment passes it too: which motors and pumps are used and how they are driven affects FUN-F3XK and FUN-6K9W. Both rest on design knowledge alone (an interface to hardware, ELI-TAJR#2); the builder left this to the designer (ELI-TAJR#12), which is not evidence either way. No upkeep by the builder (ELI-TAJR#11) does not say that devices or outside services will stay the same. Control passes the model test: a rule (FUN-563X) and a schedule (FUN-X02B) are what FUN-744S and FUN-0T69 act on; outside control no function uses either, and the grower's other conditions, the alert limits (FUN-68TR), move no equipment. Alerting passes the change test: the way a message reaches the grower's phone, the output of FUN-B59M and FUN-F1TK, is taken to rely on an outside service. That is design knowledge, the builder having left it to the designer (ELI-TAJR#12), supported by secondary and inferred findings (RES-MWRZ findings 5, 7 and 10; Home Assistant's local push is a partial exception). FUN-68TR sits with them because the limits are used only by FUN-B59M. Keeping control on its own, apart from alerting, lets the rules carry no dependence on the outside service when the network is gone (ELI-TAJR#9); whether they run through network loss and power cuts is for requirements and synthesis. FUN-24PJ and FUN-PCYS go to control because the history is there to judge the rules (ELI-TAJR#7). FUN-MYGC goes with them as a design judgement of its own: it shows the same readings, vent states and pump runs that the history keeps, a separate child for these views fails both tests, and dividing it between sensing and equipment would split one view. The placement of all three is a design judgement, not something either test shows: it widens control beyond its rule and schedule model, and control's own splitting tests it again. A new kind of measurement (left to the designer, ELI-TAJR#12; none is in the functions) would change sensing and also control and alerting; this cut does not hide that.

Rejected:
- Stop, and build or buy the whole product as one thing (for example Mycodo or Home Assistant): Candidate children pass the tests, so the stop rule does not hold. RES-MWRZ only infers that such a platform covers most functions; fit was not checked for vent motors, offline running, the two users (ELI-TAJR#4) or no upkeep (ELI-TAJR#11). The builder left reuse to the designer (ELI-TAJR#14). Whether a platform is reused to build the children is left to synthesis.
- Frontend, backend and database: A cut by technology layer; units are chosen in synthesis.
- Read, decide, act and report as stages of one pipeline: A cut by processing step. Sensing and equipment are kept only for the hardware decision each hides, not for their place in the flow.
- One local control child for sensing, rules, schedules and driving (RES-MWRZ finding 9): Running locally (ELI-TAJR#9) is about where parts run, which synthesis decides, and does not need one logical part. As one child it would mix the grower's rules and schedules with the sensor and motor hardware, which can be replaced without changing what a rule means.
- One hardware child for sensors, vents and pumps: The two sides share no inputs or outputs. Sensing gives readings and faults to control and alerting; equipment takes commands from control and reports what moved or ran. Replacing a sensor device leaves that second interface and its functions unchanged.
- A child for each sensor type, or vents apart from pumps: Vent motors and pumps can also be replaced separately, but both take commands from control and report actions back to it, so at this level separating them only repeats those interfaces. Each sensor type likewise has the same consumers. Whether equipment or sensing divides further is tested at that child's own splitting.
- Rules apart from schedules: Both command the same pumps (FUN-6K9W takes both), so what happens when they disagree would be spread over two children. Neither hides a decision from the other that the model shows.
- One user interface child for all settings and views: A layer. Each new kind of rule, schedule or limit would change it together with the child that gives that setting its meaning.
- A monitoring child for current conditions and history (FUN-MYGC, FUN-24PJ, FUN-PCYS): It fails both tests. The builder does not expect to touch anything but rules and schedules (ELI-TAJR#13, ELI-TAJR#11), and design knowledge gives no other reason to expect what is kept or shown to change. Reading, vent state and pump run mean the same inside it as outside.
- History storage apart from history display (as in Home Assistant, RES-MWRZ finding 4): No expected change or separate model tells them apart; where history is stored is a question of units.
- Spread current conditions and history over sensing and equipment, or put them with alerting: Spreading them would divide one history and one view between two hardware children. Alerting's limits and alerts make no use of the history.

Judge:
- sensing: grounded yes, wrong kind none; A sound hardware-hiding child, openly based on design knowledge about the sensor interfaces.
- equipment: grounded yes, wrong kind none; A sound child hiding how vents and pumps are driven and how their state is known.
- control: grounded partly, wrong kind none; The rule and schedule core is grounded, but the history and current views, especially FUN-MYGC, are attached by judgement without passing either test.
- alerting: grounded yes, wrong kind none; Hiding message delivery is justified, though FUN-68TR would not change with that decision.
- overall: A broadly sensible cut with weak placement of the views and alert limits, an untested time-source question, and some reliance on citations absent from the supplied model.

<details><summary>Judge's reading</summary>

**Note on citations:** the model I was given stops at ELI-TAJR#11 and contains no RES-MWRZ. I gave no weight to claims resting on #12–#14 or the research.

**sensing.** "Hides which sensor devices take these measurements and how each one is read." This is a hardware decision, found in FUN-3K2D, FUN-A2FC, FUN-05B8 and ELI-TAJR#2. The decision says its likelihood of change rests on design knowledge, so it is grounded. Although it comes first in the flow, hardware justifies it, so it isn't a processing-step cut.

**equipment.** "Hides which vent motors and pumps there are, how they are driven and how their state is known." This is grounded the same way, in FUN-F3XK, FUN-6K9W and ELI-TAJR#2. It's a sensible hardware boundary, not just a unit.

**control.** It "Owns the model of rule and schedule." These are found in FUN-563X, FUN-X02B, FUN-744S, FUN-0T69 and ELI-TAJR#3. That core holds up. "Hides how they are expressed and applied" adds little evidence of likely change. FUN-24PJ and FUN-PCYS have a purpose link through ELI-TAJR#7, but looking back to judge rules doesn't give history the rule model or a hidden decision. FUN-MYGC is weaker still: #7 doesn't cover current conditions. The decision openly calls these placements judgement. Control is therefore only partly grounded, with a monitoring remainder attached. Rejecting a separate monitoring child doesn't show that its functions belong here.

**alerting.** "Hides how a message reaches the phone." The phone outputs of FUN-B59M and FUN-F1TK support this, as do ELI-TAJR#6 and #8. The outside-service assumption is explicitly design knowledge, so the decision is grounded. FUN-68TR is the odd member: a new delivery method wouldn't change how limits are set. "Used only by FUN-B59M" explains keeping them nearby, but the change test doesn't, and no model of limits is claimed.

**The cut as a whole.** The four children are broadly sensible and aren't layers or teams. Keeping rules and schedules together suits their shared pumps. The weak spots are the history and current views in control, and the limits in alerting.

- **Clock:** FUN-0T69 depends on it, and power cuts and network loss (ELI-TAJR#9) make it worth examining. No child claims to hide the time source, and it isn't tested as a candidate. If it is bought hardware or an outside time service, design knowledge would count it as likely to change. The model doesn't say which it is.
- **Silent sensors:** "Rather know than have it act on nothing" (ELI-TAJR#6) matters to control. However, sensor faults go only to FUN-F1TK, not FUN-744S. This gap predates the cut. Later work should settle how control treats missing readings, without assuming that alerting covers it.

{"children": [{"folder": "sensing", "grounded": "yes", "wrong_kind": "none", "verdict": "A sound hardware-hiding child, openly based on design knowledge about the sensor interfaces."}, {"folder": "equipment", "grounded": "yes", "wrong_kind": "none", "verdict": "A sound child hiding how vents and pumps are driven and how their state is known."}, {"folder": "control", "grounded": "partly", "wrong_kind": "none", "verdict": "The rule and schedule core is grounded, but the history and current views, especially FUN-MYGC, are attached by judgement without passing either test."}, {"folder": "alerting", "grounded": "yes", "wrong_kind": "none", "verdict": "Hiding message delivery is justified, though FUN-68TR would not change with that decision."}], "overall": "A broadly sensible cut with weak placement of the views and alert limits, an untested time-source question, and some reliance on citations absent from the supplied model."}

</details>

## greenhouse-r1-7ea7e4

**stop**, status ended, 1 builder replies, validator 0 errors / 0 warnings.

**ADR-NP4N** (proposed): The product does not split. It stops as one part.

Reason: No candidate child passes either test, on the working assumption that none of the changes asked about in ELI-W9ZB#1 to #4 is expected. The builder left these to the agent (ELI-W9ZB#1-#4, "No preference, you decide"), so the assumption is the agent's choice and not a stated plan of the builder; the grower's wish not to touch the product after setup apart from rules and schedules (ELI-TAJR#11) supports it but does not show that nothing will change. Changing the content of rules, schedules and alert limits is ordinary use of the functions, not a change of design. Readings, vents and pumps are used in the same sense across the functions. The product can be built as one thing, in the agent's judgement from its functions - readings are taken, acted on by the grower's settings, alerted on, kept and shown, and no function is known to need building or buying apart from the others. Reusing a whole system is possible only by inference (Mycodo covers several of these functions, fit unchecked, RES-6SB1#16); two short searches found no complete hobby appliance, which is weak evidence (RES-6SB1#15). Whether it is built or an existing system is reused is left to synthesis. Showing current conditions (FUN-MYGC) stays as written (ELI-W9ZB#5). The decision stops holding if a different way of reaching the phone, new kinds of sensors or equipment, control beyond rules and schedules, or substantially different history views come to be expected. On the model test, some words are used by only a few functions (rule, schedule, alert limits). The agent reads the test as asking for a model of its own, not only a setting passed to the function that applies it. This is a judgement; a reading that counts any such word would pass Control and Alerting. The network drops and the rules must carry on without it (ELI-TAJR#9). That requires local operation but names no child - it does not by itself separate a frontend, and it fixes no way of reaching the phone. What happens to alerts while the network is gone is open (ELI-W9ZB#6); if settling it brings a choice of how to reach the phone that is likely to change, Alerting must be tested again. How conflicting pump commands are settled is also open (ELI-W9ZB#6) and touches FUN-744S, FUN-0T69 and FUN-6K9W; the cut must be looked at again when it is settled.

Rejected:
- Alerting (FUN-68TR, FUN-B59M, FUN-F1TK), the closest candidate: Change test - the way messages reach the phone would touch FUN-B59M and FUN-F1TK, and outside push services are used by some known systems (RES-6SB1#8, #11), but no function or constraint fixes a way of delivery (ELI-TAJR#9 only says the network drops) and no change to it is assumed (ELI-W9ZB#2). If a swap is expected, this rejection no longer holds. Model test - "alert limits" is used only by FUN-68TR and FUN-B59M. It is the grower's lowest and highest value for the shared readings, set in one function and applied in the other, with no further concepts or rules of its own; FUN-F1TK does not use it. The agent judges this a setting, not a model. This is the closest call.
- Control (FUN-563X, FUN-744S, FUN-X02B, FUN-0T69): Change test - control beyond rules and schedules is not assumed (ELI-W9ZB#3). Model test - "rule" belongs to FUN-563X and FUN-744S, and "schedule" to FUN-X02B and FUN-0T69, each a setting passed to the function that applies it, stated in the shared terms of readings, vents, pumps and times. "Rule" is also the grower's word beyond setting and deciding, in looking back to see whether the rules are right (ELI-TAJR#7) and running without the network (ELI-TAJR#9); "schedule" is among what the grower expects to keep changing (ELI-TAJR#11). The agent judges they make no separate model.
- Sensors and equipment (FUN-3K2D, FUN-A2FC, FUN-05B8, FUN-F3XK, FUN-6K9W): Change test - no new or replaced kinds are assumed (ELI-W9ZB#1). Model test - the agent found no word that belongs only to this group or changes meaning outside it; readings, vent state and pump run are used by control, history and display. The same holds for sensor input and actuator output taken separately (RES-6SB1#2).
- History and viewing (FUN-24PJ, FUN-PCYS, FUN-MYGC): Known platforms provide history separately (RES-6SB1#7, #10). Change test - no substantial change is assumed (ELI-W9ZB#4). Model test - "history" and "period" add no concepts beyond readings and actions over time, which mean the same as elsewhere.
- Venting and watering as separate domains: Watering is also decided from schedules (FUN-X02B, FUN-0T69), which venting is not. Both are decided from rules by FUN-744S and kept by FUN-24PJ, with the same meaning of reading and rule, and the agent judges that schedules alone give watering no separate model. A separate watering unit (RES-6SB1#12) is not assumed (ELI-W9ZB#1).
- Sensing, deciding and acting: A cut along processing steps, so a change to the data would reach every child.
- Unattended control and a user frontend (RES-6SB1#1): A cut by technology layer, which is a question of units for synthesis.
- Alert delivery alone, apart from deciding when to alert (RES-6SB1#5,: Change test - no change of delivery is assumed (ELI-W9ZB#2). Model test - no function or constraint gives delivery any word or model of its own.

Judge:
- (stop): grounded partly, wrong kind none; The stop is defensible from the functions and ELI-TAJR, but it partly relies on entries absent from the model and never tests safe actuation as a candidate.
- overall: One part is sensible because the model shows no likely design change or clearly separate vocabulary, though the safety gap around vents, pumps and silent sensors should be recorded.

<details><summary>Judge's reading</summary>

**The stop**

**Grounding.** There is no child purpose to quote. The decision says "No candidate child passes either test", assuming none of the changes in ELI-W9ZB#1–#4 is expected. ELI-W9ZB isn't in the model I was given, so I can't check those entries, the "no preference" answers or the open points in #6. RES-6SB1 and Mycodo don't count as grounding.

The main result holds without them:
- **Change test:** The only change the model shows is the grower editing rules and schedules (ELI-TAJR#11) and checking whether the rules are right (ELI-TAJR#7). FUN-563X and FUN-X02B already handle that as normal use. Nothing shows that sensor or equipment kinds, phone delivery, control methods or history views are likely to change. ELI-TAJR#11 is about what the grower will touch, so it says little about design stability. The decision rightly calls that support limited.
- **Model test:** Readings, vent state and pump run pass across control, history and display (FUN-744S, FUN-24PJ, FUN-MYGC) with no visible change of meaning. "Rule", "schedule" and "alert limits" each describe a grower setting and how it is applied. Calling these too thin to be separate models is a reasonable judgement, and the decision openly says so. It is stricter than a literal "means nothing outside" reading. The grower's wider use of "rule" (ELI-TAJR#7, #9) supports keeping it as shared language.

**Wrong kind of cut.** The stop makes no cut. It rightly rejects the sense–decide–act split as processing steps and the frontend split as a layer. "Built as one thing" fits the single computer (ELI-TAJR#2), but it remains the agent's judgement. The hardware alone wouldn't justify stopping.

**Sense.** One part looks sensible for this small product. The main omission is a candidate around safe actuation. The worst losses are vents left shut and pumps left on (ELI-TAJR#5), and the grower would rather be told than have it "act on nothing" (ELI-TAJR#6). FUN-6K9W also takes commands from both FUN-744S and FUN-0T69.

The decision notes the command conflict, but never tests whether safe limits and command arbitration form their own model. It also doesn't mention that sensor faults go only to FUN-F1TK, not FUN-744S. No function explicitly limits pump running or protects against shut vents. This may be a gap in the functions more than proof of a child. The model shows no likely change or distinct vocabulary there, so it doesn't overturn the stop. It should still be recorded.

Alerting is fairly treated as a close candidate. The conditions for reopening it are useful. Alerts during network loss are a real question under ELI-TAJR#6 and #9.

**The cut as a whole.** Stopping is defensible from the model. Parts of its stated support can't be checked here, and its candidate testing misses the safety concern.

{"children": [{"folder": "(stop)", "grounded": "partly", "wrong_kind": "none", "verdict": "The stop is defensible from the functions and ELI-TAJR, but it partly relies on entries absent from the model and never tests safe actuation as a candidate."}], "overall": "One part is sensible because the model shows no likely design change or clearly separate vocabulary, though the safety gap around vents, pumps and silent sensors should be recorded."}

</details>

