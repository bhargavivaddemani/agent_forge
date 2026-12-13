# Workflow report: it_helpdesk_ticket_handling

- Steps: 12 (5 decisions)
- Tools mentioned: ticketing system, knowledge base
- Archetype: **triage-and-route**

## Archetype scores

| Archetype | Score |
|---|---|
| approval-flow | 0 |
| triage-and-route | 13 |
| intake-validate-record | 0 |

## Task map

| Step | Kind | Description | Outcomes |
|---|---|---|---|
| do_1 | action | Every new ticket is first classified as hardware, software or access | done -> check_2 |
| check_2 | check | Check: Access tickets | yes -> do_2, no -> check_3 |
| do_2 | action | route to the identity team | done -> END |
| check_3 | check | Check: software tickets | yes -> do_3, no -> check_4 |
| do_3 | action | search the knowledge base first | done -> check_4 |
| check_4 | check | Check: the knowledge base has a fix | yes -> do_4, no -> check_5 |
| do_4 | action | send the fix to the user and close the ticket | done -> END |
| check_5 | check | Check: there is no fix | yes -> do_5, no -> check_6 |
| do_5 | action | assign the ticket to a support engineer | done -> END |
| check_6 | check | Check: Hardware tickets | yes -> do_6, no -> do_7 |
| do_6 | action | route to the field engineer | done -> END |
| do_7 | action | Urgent tickets from executives skip the queue | done -> END |

## Where each fact should live

Heuristic suggestion, to be reviewed by a person.

| Step | Place | Why |
|---|---|---|
| do_1 | ontology | A fixed set of categories; model it once so every agent uses the same terms. |
| check_2 | ontology | A fixed set of categories; model it once so every agent uses the same terms. |
| do_2 | prompt | A short, stable instruction; the prompt is enough. |
| check_3 | ontology | A fixed set of categories; model it once so every agent uses the same terms. |
| do_3 | RAG | Large text that changes; retrieve it at run time instead of copying it into a prompt. |
| check_4 | RAG | Large text that changes; retrieve it at run time instead of copying it into a prompt. |
| do_4 | prompt | A short, stable instruction; the prompt is enough. |
| check_5 | prompt | A short, stable instruction; the prompt is enough. |
| do_5 | prompt | A short, stable instruction; the prompt is enough. |
| check_6 | ontology | A fixed set of categories; model it once so every agent uses the same terms. |
| do_6 | prompt | A short, stable instruction; the prompt is enough. |
| do_7 | ontology | A fixed set of categories; model it once so every agent uses the same terms. |

## Open questions for the expert

- Not clear who decides what counts as urgent.
