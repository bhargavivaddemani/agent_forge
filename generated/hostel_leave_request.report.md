# Workflow report: hostel_leave_request

- Steps: 10 (3 decisions)
- Tools mentioned: email, leave records
- Archetype: **approval-flow**

## Archetype scores

| Archetype | Score |
|---|---|
| approval-flow | 3 |
| triage-and-route | 0 |
| intake-validate-record | 0 |

## Task map

| Step | Kind | Description | Outcomes |
|---|---|---|---|
| do_1 | tool | Look up the student's remaining leave days | done -> check_2, failed -> END |
| check_2 | check | Check: it is exam week | yes -> do_2, no -> check_3 |
| do_2 | action | reject the leave request | done -> END |
| check_3 | check | Check: the student has no leave days left | yes -> do_3, no -> check_4 |
| do_3 | action | reject the leave request | done -> END |
| check_4 | check | Check: the leave is longer than 3 days | yes -> do_4, no -> check_5 |
| do_4 | action | call the parents to confirm | done -> check_5 |
| check_5 | judge | Judge: the reason sounds genuine | yes -> do_5, no -> do_6 |
| do_5 | action | approve the leave | done -> END |
| do_6 | action | Otherwise send the request to the warden for a decision | done -> END |

## Where each fact should live

Heuristic suggestion, to be reviewed by a person.

| Step | Place | Why |
|---|---|---|
| do_1 | prompt | A short, stable instruction; the prompt is enough. |
| check_2 | prompt | A short, stable instruction; the prompt is enough. |
| do_2 | prompt | A short, stable instruction; the prompt is enough. |
| check_3 | prompt | A short, stable instruction; the prompt is enough. |
| do_3 | prompt | A short, stable instruction; the prompt is enough. |
| check_4 | prompt | A small rule with a number; keep it in the prompt or config so it is easy to change. |
| do_4 | prompt | A short, stable instruction; the prompt is enough. |
| check_5 | prompt | A short, stable instruction; the prompt is enough. |
| do_5 | prompt | A short, stable instruction; the prompt is enough. |
| do_6 | prompt | A short, stable instruction; the prompt is enough. |

## Open questions for the expert

- Not sure what happens during festival holidays.
