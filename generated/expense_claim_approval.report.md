# Workflow report: expense_claim_approval

- Steps: 8 (3 decisions)
- Tools mentioned: email, finance system
- Archetype: **approval-flow**

## Archetype scores

| Archetype | Score |
|---|---|
| approval-flow | 6 |
| triage-and-route | 0 |
| intake-validate-record | 0 |

## Task map

| Step | Kind | Description | Outcomes |
|---|---|---|---|
| do_1 | action | When a claim comes in, first check that a receipt is attached | done -> check_2 |
| check_2 | check | Check: there is no receipt | yes -> do_2, no -> check_3 |
| do_2 | action | reject the claim and tell the employee | done -> END |
| check_3 | check | Check: the amount is under 5000 | yes -> do_3, no -> check_4 |
| do_3 | action | approve it | done -> END |
| check_4 | check | Check: the amount is 5000 or more | yes -> do_4, no -> do_5 |
| do_4 | action | send it to the department manager | done -> do_5 |
| do_5 | action | The manager approves or rejects within 3 days | done -> END |

## Where each fact should live

Heuristic suggestion, to be reviewed by a person.

| Step | Place | Why |
|---|---|---|
| do_1 | prompt | A short, stable instruction; the prompt is enough. |
| check_2 | prompt | A short, stable instruction; the prompt is enough. |
| do_2 | prompt | A short, stable instruction; the prompt is enough. |
| check_3 | prompt | A small rule with a number; keep it in the prompt or config so it is easy to change. |
| do_3 | prompt | A short, stable instruction; the prompt is enough. |
| check_4 | prompt | A small rule with a number; keep it in the prompt or config so it is easy to change. |
| do_4 | prompt | A short, stable instruction; the prompt is enough. |
| do_5 | prompt | A small rule with a number; keep it in the prompt or config so it is easy to change. |

## Open questions for the expert

- Not sure what happens when the manager is on leave.
