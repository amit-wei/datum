# Logbook rerun: results

Written by check.py; do not edit by hand.

## #66 (to the end of requirements)

| Part | Depth | Steps closed | Outcome | Children | functions | scenarios | losses | hazards | elicitation | research | spikes | requirements |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| the product | 0 | functional-analysis, requirements | - | - | 36 | 30 | 5 | 8 | 16 | 6 | 0 | 204 |

## logbook-r1-22637c

Status: paused: some parts not run. Cost: $16.76. Validator: ERRORS 0, WARNINGS 0.

| Part | Depth | Steps closed | Outcome | Children | functions | scenarios | losses | hazards | elicitation | research | spikes | requirements |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| the product | 0 | functional-analysis, splitting | split | records, rules, logbook-export, account-access, device-sync | 35 | 22 | 6 | 9 | 12 | 3 | 0 | 0 |
| records | 1 | - | - | - | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| rules | 1 | - | - | - | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| logbook-export | 1 | - | - | - | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| account-access | 1 | functional-analysis, splitting | stop | - | 10 | 0 | 0 | 0 | 3 | 1 | 0 | 0 |
| device-sync | 1 | - | - | - | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Judge, the product: level partly, stop rule n/a. The split is well grounded with five justified children, but several functions hold detail only one child would verify.

Judge, account-access: level partly, stop rule applied. The stop is sound, since the sign-in service is the one decision and it touches everything, but a few functions carry detail below resolution or belonging to records and device sync.
