# Reference: regional-transit (not for the runs)

Child under test: `samples/regional-transit/.datum/model/product/service-operations/`
(38 functions, 2 ELI records, 2 losses, 6 scenarios, 6 hazards; functional analysis closed, splitting open).

## Expected cut

A strong engineer splits it (it is not a stop), into roughly five to seven children:

| Child | Holds | Why it is its own part |
|---|---|---|
| Vehicle tracking | receive reports, match report to vehicle and trip, clean, place along route, mark silent vehicles, load estimate input | Hides the onboard equipment and report formats (three operator systems, one being replaced next year, some vehicles with no reports). Its model is the vehicle report. |
| Arrival prediction | typical running times, arrival estimate with confidence | Hides the prediction method, which the builder says will be improved over years (statistics, later learning). |
| Live feed | publish the live service state | Hides the national open-data format being revised. May be folded into prediction or tracking. |
| Disruption management | raise, scope, rate by operator rules, close, suggest actions, rider message | Hides the per-operator rules for late and cancelled, reviewed yearly. Its vocabulary is disruption, diversion, short turn. |
| Driver duties | duties, absence, cover, hours check, assign | Hides the hours rules (law and union agreements). Its model is duty, block, hours worked; the schedule side says trip. |
| Control room and dispatch | live picture, apply change, hold, instruct, driver replies, take-over, action log, alerts, incidents, escalation | The controller's working model; scoped by operator. Could split again into safety alerts and incidents versus instructions. |
| Service record | what actually ran, punctuality, replay | Hides the ministry's punctuality definition; model is the as-run record, kept long term. |

Decisions likely to change named by the builder: onboard equipment, prediction method, late and cancelled rules, ministry punctuality definition, drivers' hours rules, open-data format (from the parent). Vocabularies: trip and stop (schedule), vehicle report and position (telemetry), duty, block and hours (rostering), disruption (service state), as-run record.

## Plausible alternatives

- Merge tracking, prediction and live feed into one "live vehicle state" part. Defensible if the builder expects the prediction method to stay simple; weaker given what was said.
- Merge driver duties into dispatch. Weak: the hours rules change on a different schedule and the vocabulary differs.
- Merge service record into disruption management. Weak: different retention, different reason to change.
- Split safety alerts and incidents out as their own part (hazard-driven). Allowed only as far as it holds its own model; risk alone is not a criterion.

## Poor cuts

Along processing steps (receive, clean, compare, publish); by user (dispatcher, controller, planner); a part per operator; a part per vehicle kind (bus, tram, ferry) as the first cut.
