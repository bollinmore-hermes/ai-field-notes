# Technical Supplement: PKCE Exchange and OmniAuth Callback Responsibilities

Research date: 2026-12-27

## Scope and evidence

This supplement supports the beginner installment's single hypothetical expense-application handoff. It uses two official-source excerpt contexts, not a running integration or full specification review. The earlier installment's supplied excerpt establishes the continuity with an SSO overview; this report's source identifiers belong only to the current evidence packet.

- [R01] OmniAuth README, retrieved 2026-12-27: https://raw.githubusercontent.com/omniauth/omniauth/master/README.md
- [R02] Auth0, Authorization Code Flow with Proof Key for Code Exchange, retrieved 2026-12-27: https://auth0.com/docs/get-started/authentication-and-authorization-flow/authorization-code-flow-with-pkce

R01 is a mutable master-branch document, not evidence for a pinned installed release. R02 describes Auth0's documented flow; it does not establish the behavior of an arbitrary OmniAuth strategy.

## Accepted responsibility mapping

**Calling application and authorization server:** R02 describes a caller-created verifier and derived challenge. The challenge is sent in the authorization process; Auth0's SDK subsequently sends the code and verifier to `/oauth/token`. The authorization server performs the challenge/verifier check. This report describes established message and API responsibilities only. [R02]

**OmniAuth's documented successful handoff:** The README says that the Authentication Hash is placed in the Rack environment on a request to `/auth/:provider/callback`. It describes the contents in terms of information obtained through the utilized strategy. The application supplies the matching endpoint. [R01]

**Application-owned completion:** OmniAuth intentionally does not automatically associate the result with a User model and leaves the application's flow to its implementer. Account selection, provisioning policy, session establishment, and subsequent access decisions are therefore not demonstrated by the generic callback description. These are proposed review areas, not a claim that every application implements identical steps. [R01]

**Provider-strategy integration:** Combining the two sources motivates checking which selected component performs the exchange and provider-response processing. It does not prove that OmniAuth core, a particular strategy, or any SDK implements PKCE in the hypothetical scenario. The report intentionally supplies no executable configuration or claimed strategy capability. [R01][R02]

## Corrections to the local synthesis

1. The local wording blurred who verifies PKCE. R02 assigns the documented check to the authorization server, not the caller.
2. Replace the broad claim that PKCE ensures a client's safety with the narrower documented functional sequence. No general security certification follows from these excerpts.
3. Read OmniAuth's statement about doing nothing beyond setting callback environment information in its handoff context. It is not a universal assertion that the framework performs no other work; the supplied context also mentions request-phase protection. This installment does not evaluate that separate mechanism. [R01]
4. Keep logical boundaries distinct without inventing separate HTTP callback requests or a strategy's internal call sequence. Neither excerpt establishes the exact composition of a combined integration.
5. Do not require the application-facing Authentication Hash to expose the verifier. Neither excerpt establishes that field, its necessity in the hash, or a complete hash schema. An absent documented field here is an evidence gap, not a demonstrated implementation defect.

## Proposed verification work, not executed work

A future integration review could pin the OmniAuth and strategy versions, inspect the actual strategy's PKCE and provider-response handling, record its documented output schema, and trace the application's account/session branch for successful and unsuccessful outcomes. It could then exercise the concrete integration under its approved test environment. These are proposed checks, not findings or results.

Unresolved points include verifier ownership and lifecycle, exact response-validation duties, the mapping from provider identity to the local account, callback failure behavior, and local session handling. Refresh-token behavior and any broader deployment assessment remain outside scope. No application or hardware experiments were executed.

## Interpretation limit

The evidence supports a conceptual separation of protocol exchange, framework data handoff, and application decisions. It does not prove end-to-end interoperability, OIDC conformance, a completed login, or access to a particular resource. The hypothetical employee scenario is an explanatory synthesis, not additional empirical evidence.
