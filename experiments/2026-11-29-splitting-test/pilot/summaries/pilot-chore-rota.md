# pilot-chore-rota: the runs side by side

Written by check.py. Each run is a fresh agent; the judge saw one run at a time.

## pilot-chore-rota-r1-4f5439

**split**, status stopped by hand: went on to reopen functional analysis, 2 builder replies, validator 0 errors / 0 warnings.

| Child | Purpose | Contributes to |
|---|---|---|
| rota | Knows who lives in the flat, what the chores are, whose turn each one is and what has been done. Holds the model of turns: a "turn", whose go it is at a chore, is worked out from the household, how often each chore is due, last week's rota and the record of chores done, and means nothing to the carrying of messages. | FUN-N6AM, FUN-XTGX, FUN-7QPX, FUN-C5AE |
| messaging | Carries messages between the product and each person: their chores out on Monday morning, and their done reports back. Hides the decision of which message channel is used, and so how a person is addressed and recognised on it: text now, probably a group chat app, not yet picked, next year (ELI-SG0A#3). | FUN-N6AM, FUN-C5AE, FUN-V6B2 |

**ADR-YMKP** (proposed): The product splits into two children, rota (PRT-70YW) and messaging (PRT-JWBR).

Reason: Messaging passes the change test. The message channel is expected to change from text to a group chat app that has not been picked (ELI-SG0A#3). FUN-V6B2 sends over it, done reports come back over it (FUN-C5AE), and where messages reach a person differs with it (FUN-N6AM), so messaging contributes to all three. Which chore is done and who is in the household do not depend on the channel. Rota passes the model test: "turn" (FUN-7QPX, ELI-SG0A#2), whose go it is at a chore so that everyone does about the same amount, has its meaning from the household, the chores, last week's rota and the record of chores done, and means nothing to the carrying of messages. The builder left these to the agent (ELI-A0KB), which chose that reports come back over the same channel and move with it, since the others install nothing and one has no smartphone; that contact details are entered with the household list; and that no change to the turn rule, the lists or the message wording is assumed; a planned change to any of these would reopen the cut. If the chosen chat app cannot receive replies, how reports arrive must be decided again.

Rejected:
- Stop, and build or buy the whole product as one thing: Messaging passes the change test, so the stop condition is not met. In the small survey in RES-BTTG (summaries only, no code read or run), no whole tool seen was shown to meet every constraint and function; for example, Donetick needs member accounts, against others installing nothing and only getting texts and reporting chores (ELI-SG0A#4, ELI-SG0A#5), and chorotate is designed for Cloudflare, not the old laptop (ELI-SG0A#4). The closest, chore-dungeon, needs Twilio and a tunnel, and the pages seen do not show every rota rule or a licence.
- A separate child for the household and chore lists (FUN-N6AM, FUN-XTGX): No change to the lists is assumed apart from contact details, which change with the channel, and "person" and "chore" mean the same there as in making the rota. It would only add an interface.
- A separate child for marking chores done (FUN-C5AE): "Chore" and "this week" mean the same as in the rota, which depends on the record (FUN-7QPX). The part of reporting that changes with the channel is in messaging, which leaves done-marking no decision of its own to hide.
- A separate child for the rule that shares out turns (FUN-7QPX alone): No change to the rule is assumed (ELI-A0KB#4), and it works in the same "chore", "person" and "week" as the lists and the done record. "turn" belongs to rota as a whole, which those records feed.
- A separate child for the Monday timing: It is a processing step in sending (FUN-V6B2). No decision or vocabulary in the model sets it apart.
- A separate child for the wording of the message (listed apart in RES-BTTG finding 2): No change to the wording on its own is assumed (ELI-A0KB#4), and it has no words of its own. It is part of sending a person their chores (FUN-V6B2).
- Cut into front end, back end and database: These are layers, which are a question of units for synthesis.

Judge:
- rota: grounded yes, wrong kind none; A coherent child with a modest but supported model of turns, though last week's rota isn't a listed input.
- messaging: grounded yes, wrong kind none; The expected channel change clearly justifies it, but return reports are an assumption and responsibility for addresses and reply interpretation is unclear.
- overall: The two-way split is sensible and follows the owner's expected channel change, but the boundary for addresses and incoming reports needs to be clearer.

<details><summary>Judge's reading</summary>

**messaging (PRT-JWBR)**

- **Purpose:** "Carries messages between the product and each person: their chores out on Monday morning, and their done reports back. Hides the decision of which message channel is used, and so how a person is addressed and recognised on it…"
- **Grounding:** The core decision is well grounded. ELI-SG0A#3 says text is used "for now", a group chat app will probably replace it, and the app isn't picked. This affects FUN-V6B2.
- **Return path:** The model doesn't show that done reports use this channel. FUN-C5AE and ELI-SG0A#5 only say people report chores. The attempt relies on ELI-A0KB, which isn't in the supplied record, and describes this as the agent's choice. It's plausible, but it isn't an owner fact.
- **Addresses:** FUN-V6B2 sends to phones, but FUN-N6AM takes only a name and whether the person joins or leaves. The purpose says messaging hides how people are addressed, while the decision has contact details entered with the household list. It doesn't clearly say who defines, holds or validates them. If rota does, a channel change reaches into rota.
- **Other gaps:** It's also unclear who turns an incoming reply into "which chore, and who did it". Monday timing sits here, although changing channel wouldn't change it.
- **Kind:** It isn't merely a sending step or a technology box, because its boundary follows the expected channel change.

**rota (PRT-70YW)**

- **Purpose:** "Knows who lives in the flat, what the chores are, whose turn each one is and what has been done. Holds the model of turns…"
- **Grounding:** "Turn" appears in ELI-SG0A#1 and #2 and in FUN-7QPX's definition. The household, chore frequency and done record are FUN-7QPX inputs. "Last week's rota" isn't a listed input, although the no-repeat rule implies some memory of last week's assignments. The done record may not supply this if chores go undone.
- **Strength:** The model test passes modestly. "Turn" has no role in carrying messages, but "chore" and "person" aren't shown to change meaning across the boundary. Much of rota is what remains after taking out messaging. It still hangs together, and the model gives no reason to split the lists, done record or sharing rule.
- **Kind:** It spans several functions around one subject, so it isn't a layer, unit, step or team cut.

**The cut as a whole**

Two children is sensible: the one change the owner clearly expects gets its own place. I see no other expected change left unhidden. The flatmate leaving is an ordinary FUN-N6AM operation, as well as the likely occasion for switching channels. The main repair is to settle the boundary for addresses and reply interpretation. Statements resting on ELI-A0KB, including that no rule, list or wording changes are assumed, can't be checked against this model.

{"children": [{"folder": "rota", "grounded": "yes", "wrong_kind": "none", "verdict": "A coherent child with a modest but supported model of turns, though last week's rota isn't a listed input."}, {"folder": "messaging", "grounded": "yes", "wrong_kind": "none", "verdict": "The expected channel change clearly justifies it, but return reports are an assumption and responsibility for addresses and reply interpretation is unclear."}], "overall": "The two-way split is sensible and follows the owner's expected channel change, but the boundary for addresses and incoming reports needs to be clearer."}

</details>

