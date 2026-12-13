# Workflow report: vendor_onboarding

- Steps: 11 (4 decisions)
- Tools mentioned: email, finance system
- Archetype: **intake-validate-record**

## Archetype scores

| Archetype | Score |
|---|---|
| approval-flow | 1 |
| triage-and-route | 0 |
| intake-validate-record | 9 |

## Task map

| Step | Kind | Description | Outcomes |
|---|---|---|---|
| do_1 | action | A new vendor must submit a registration form with tax and bank details | done -> do_2 |
| do_2 | action | First check that all required documents are present | done -> check_3 |
| check_3 | check | Check: something is missing | yes -> do_3, no -> check_4 |
| do_3 | action | ask the vendor to resubmit | done -> END |
| check_4 | check | Check: the documents are complete | yes -> do_4, no -> check_5 |
| do_4 | action | run a compliance check | done -> check_5 |
| check_5 | check | Check: the compliance check fails | yes -> do_5, no -> check_6 |
| do_5 | action | reject the vendor and record the reason | done -> END |
| check_6 | check | Check: it passes | yes -> do_6, no -> do_7 |
| do_6 | action | create the vendor in the finance system and send a welcome email | done -> END |
| do_7 | action | Contracts above 50000 also need legal review | done -> END |

## Where each fact should live

Heuristic suggestion, to be reviewed by a person.

| Step | Place | Why |
|---|---|---|
| do_1 | prompt | A short, stable instruction; the prompt is enough. |
| do_2 | RAG | Large text that changes; retrieve it at run time instead of copying it into a prompt. |
| check_3 | prompt | A short, stable instruction; the prompt is enough. |
| do_3 | prompt | A short, stable instruction; the prompt is enough. |
| check_4 | RAG | Large text that changes; retrieve it at run time instead of copying it into a prompt. |
| do_4 | prompt | A short, stable instruction; the prompt is enough. |
| check_5 | prompt | A short, stable instruction; the prompt is enough. |
| do_5 | prompt | A short, stable instruction; the prompt is enough. |
| check_6 | prompt | A short, stable instruction; the prompt is enough. |
| do_6 | prompt | A short, stable instruction; the prompt is enough. |
| do_7 | prompt | A small rule with a number; keep it in the prompt or config so it is easy to change. |

## Open questions for the expert

- How long do we keep rejected vendor records?
