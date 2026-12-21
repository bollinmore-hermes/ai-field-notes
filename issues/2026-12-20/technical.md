# WebSocket and RabbitMQ: Evidence Boundaries and Recovery Design

Research and edition date: December 20, 2026. Advanced supplement to the beginner report.

## Accepted evidence

- MDN describes connection management and sending/receiving through the WebSocket object, with distinct close and message events. Event receipt is not an application job-completion protocol. The second statement is an architectural inference about the signal's meaning, not a claim that all WebSocket-based products lack recovery features. [R01][R02][R03]
- RabbitMQ documents publisher confirms and consumer acknowledgements as independent mechanisms with different peers and responsibilities. A publisher confirmation does not attest to consumer processing. [R04]
- The reliability guide associates acknowledgements with receipt/handling and responsibility transfer. Consumers should complete their intended handling before acknowledging; the broker can then mark a delivery for deletion. Do not reduce every acknowledgement to a transport-only signal. [R05]
- The work-queues tutorial describes requeue/redelivery after consumer or connection failure without an acknowledgement. Apply this to its manual-acknowledgement setting; do not generalize it to auto-acknowledge, every protocol, every queue type or an unconditional delivery guarantee. [R06]

## Reasoned failure window, not a measured experiment

The report's stored-result-before-acknowledgement scenario combines two separately observable boundaries. If an effect is recorded but its delivery is unacknowledged, redelivery does not prove that the effect is absent. This motivates an explicit repeated-work policy. It does not establish that a specific database/broker integration is atomic, idempotent or exactly-once.

A candidate job record could track an owner, job ID, state, result reference and state version. A reconnecting client could obtain an authorized snapshot and resume updates with a documented ordering/reconciliation policy. Those fields and actions are proposals, not a shipping API, tested schema or RabbitMQ guarantee.

## Corrections made during review

The local handoff accurately quoted the sources but sometimes broadened them too far. Main narrowed claims that API documentation proves universal absence of recovery; rejected an unsupported assertion that the official documentation contains no duplicate warnings; and did not accept a blanket separation of persistence from confirms. The original local evidence remains unchanged in private records.

## Remaining deployment questions

- Queue type, message persistence, replication and broker restart behaviour were not established as a complete configuration.
- The excerpted sources do not settle every retransmission, publisher-outcome or duplicate-effect policy.
- An idempotency key without a verified concurrency and side-effect strategy is insufficient evidence of safe repetition.
- Browser recovery, event ordering, cancellation, result retention and authorization races were not implemented or tested.

## What actually ran

A local investigator performed bounded lexical searches over approved MDN and RabbitMQ URL indexes and fetched official pages. Main reviewed the compact handoffs and decisive original contexts. This was source-based research, not an application benchmark or a broker deployment. Website build and release checks establish delivery integrity only.

## Continuation

The December 12 edition introduced WebSocket/broker roles and acknowledgement distinctions. This installment adds the interrupted report-generation scenario, stale-versus-current UI states, the result-before-ack failure window, and a concrete reconciliation/testing checklist. It deliberately leaves unsupported restart-durability and exactly-once claims unresolved.
