# Analytics Evidence Boundaries and a Proposed Onboarding Contract

Research date: 2026-12-28

## What the collected excerpts establish

The capture documentation introduces custom-event capture. Its Python example explicitly describes a no-context/no-explicit-identifier event as personless, with an automatically generated `distinct_id`. This is evidence for that API example, not evidence that it produces an anonymous person later mergeable through a browser flow. [R01]

The identification documentation describes a locally stored anonymous identifier in its site/app explanation. Its identification context describes merging an anonymous person into an identified person and linking the identifiers, with before/after-login history available by lookup using either identifier. These are documented semantics of the described identification flow, not a measured deployment result. [R02]

## Corrections to the investigator's draft claims

- Separate capture from identification without implying one universal cross-SDK sequence. In particular, do not equate Python personless capture with the browser anonymous-person model. [R01][R02]
- Replace the claim that all subsequent events bind to one identifier with the narrower supported history-linking statement. Identity propagation across devices, workers, resets, and every future call was not established. [R02]
- A table-of-contents entry named “Reset on logout” does not establish reset semantics. The earlier reports' logout-boundary lesson is continuity context, not fresh evidence for this installment.
- The packet's summary overstates its evidence when it says reset does not delete historical data or cancel workers. This report instead says that identity linkage is not proof of deletion, token revocation, or worker cancellation. None was tested.
- A capture example does not prove network delivery, ingestion, query visibility, or meaningful product outcomes. No delivery guarantees were inferred from the excerpt. [R01]

## Proposed measurement contract, not a verified configuration

The beginner example proposes an account-level outcome: newly registered accounts in a specified week that recorded an onboarding start and then saved a first project within seven days of that start. Eligibility is limited to registered accounts with a start; this intentionally excludes anonymous visitors who never register.

A possible implementation specification would require the following decisions before deployment:

1. Fix the timezone and registration-week boundaries. Define which start qualifies when an account starts repeatedly.
2. Define a successful save in application terms. Propose emitting the outcome after success is confirmed, rather than treating a button click as success.
3. Count eligible accounts once and count each qualifying account once in the numerator. Do not use raw event totals as account counts.
4. Decide how to handle late-arriving records, missing identifiers, repeated submissions, and incomplete seven-day observation windows.
5. Agree on identity handling and a minimal permitted property set. Do not assume the example authorizes collecting email or other personal data.
6. Verify event placement and resulting records separately from verifying the final analytical query.

These are editorial design recommendations. The collected excerpts do not document or validate this particular funnel, query, denominator, attribution rule, or time-window configuration. The measure would be a limited indicator of reaching a defined milestone; interpreting it as satisfaction or a causal effect would exceed its definition.

## Unresolved deployment gaps

No application or hardware experiments were executed.

The investigation does not establish the application's SDK version, initialization, consent setup, account identifiers, event placement, delivery status, retry behavior, duplicate handling, cross-device identity behavior, reset implementation, or dashboard configuration. No conversion result, production record, or user outcome was observed. Any later implementation check should preserve the distinction between documentation support, executable integration checks, and agreement on the product question.

The new contribution is a proposed decision framework connecting capture, attribution, and measurement—not additional evidence that an application has already implemented any of them.
