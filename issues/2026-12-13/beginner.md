# SSO, OAuth, OpenID Connect and JWT: From Login to a Safe API Request

**December 13 edition, prepared from December 12 research and released in advance.** This is a conceptual walkthrough, not a tested login service or a production security recipe.

Our previous issue asked what a success message actually proves. Login is another place where several different successes can look like one. A person signs in, a token appears, an API accepts a job, and the page later says “done.” Each step has a different responsibility.

## 1. Four names, four different questions

**SSO—single sign-on—is the experience of reusing a sign-in session across applications.** It is not the name of a token format. In the identity-provider setup discussed here, a shared sign-in session helps avoid asking the person to authenticate again. [R01][R06]

**OAuth 2.0 concerns delegated access to protected resources.** Its access token is used when calling a resource such as an API. OAuth alone should not be treated as your complete user-login protocol. **OpenID Connect, or OIDC, adds a standardized authentication layer on top of OAuth**, including an ID token and identity-related information. [R01][R02]

**JWT—JSON Web Token—is a data representation, not a login flow or a permission policy.** Recognizing a JWT-shaped string does not establish that it is valid, intended for your API, or allowed to perform the requested action. Do not assume every access token can or should be decoded as a JWT. Okta's guide even warns that its organization-server access tokens should be treated as opaque by applications that are not their intended consumer. [R02][R03][R07]

## 2. Follow one browser login

Imagine a support website where a signed-in user can request a report.

The app sends the user through its supported OIDC login integration. For public clients that cannot safely keep a client secret, Auth0 documents authorization code flow with **PKCE—Proof Key for Code Exchange**. The application creates a verifier and sends a derived challenge during authorization; code redemption is checked against that verifier. [R05]

The point is to bind redemption of the authorization code to the application that initiated the flow. PKCE is not a replacement for HTTPS, a secure SDK integration or the API's own authorization checks. You should not invent a permanent browser-side client secret as a substitute.

The resulting login information and API access have separate roles. Do not substitute an ID token for the API's intended access token merely because both may look like JWTs. Follow the actual token contract of the application and API. [R01][R04]

## 3. Decoding is inspection; validation is a security decision

Opening a token's JSON payload can help you inspect it. It does not prove the claims are trustworthy. Auth0's guide distinguishes a library's verification operation from simply decoding a token. [R03]

For the signed-token path in this walkthrough, the API must use the appropriate trusted signing keys and validate the relevant claims. The Okta example includes signature, issuer and lifetime checks. Auth0 separately documents checking **audience**, meaning the intended API, and **scopes**, meaning the permissions granted for access. [R04][R07]

Ask these questions before accepting the request:

- Was the token issued by an authorization server this API is configured to trust?
- Is its signature valid and its lifetime acceptable?
- Is this API an intended audience?
- Does the request have the required permissions?

These questions are not a copy-and-paste implementation. In particular, the Okta sample temporarily sets audience validation to false and explicitly refers to additional audience checks. That line is not permission to omit the final check. Its clock-skew example is also not a universal setting for every application. [R07]

Signed data is not automatically confidential. The Auth0 page's signed-JWT discussion must not be generalized into a claim that all JWT formats are unencrypted. Avoid sharing real tokens in public debugging tools. [R03]

## 4. API acceptance is not background-job completion

After validation and authorization, the API might accept the report request and schedule work. That is still not proof that the report was generated.

Connect this to the earlier WebSocket/RabbitMQ discussion: the UI should distinguish request acceptance, processing and completion. A worker needs an explicit policy for which user or service authority it acts under, and what happens if permissions change. A status update is not itself an authorization decision.

This is an architectural checklist, not a newly deployed worker. The research did not establish a particular system's job-cancellation or token-revalidation behavior.

## 5. Logout is a collection of boundaries

Auth0's logout guide describes application, Auth0 SSO and upstream identity-provider session layers. Clearing the application's session does not establish that every other session has ended. Logging out of an upstream provider can also affect applications beyond this one, so the intended scope matters. [R06]

Do not infer from a successful logout screen that all previously issued API tokens were immediately revoked, or that an accepted background job was cancelled. Those are separate policies and implementation checks; this pass did not validate them.

The same separation helps with analytics. Resetting a PostHog identity after logout addresses future event attribution; it is not proof of token revocation, historical-data deletion or worker cancellation. That connection reuses the previous issue's identity-boundary lesson, not a new analytics experiment.

## What to take away

Treat **sign-in, token validation, API authorization, job completion and logout scope** as separate acceptance gates. For each success message, ask what was verified—and what still has to be checked.

No real login, credentials, JWT validation code, API calls, background worker or logout integration was executed for this issue. The optional advanced page lists source qualifications and unresolved production questions.
