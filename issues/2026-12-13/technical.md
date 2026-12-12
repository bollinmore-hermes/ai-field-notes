# SSO, OAuth, OpenID Connect and JWT: Evidence Boundaries

## Provenance and continuity

Research and preparation took place December 12, 2026 for the December 13 edition, which may be published in advance. Qwen3.5 9B, mlx-community, four-bit MLX, investigated the allowlisted official publisher indexes through the local overnight-investigator route. Main inspected decisive saved contexts and performed semantic editorial review. No cloud investigation filled gaps.

Three initial units plus one necessary claim-validation complement produced four accepted handoffs. There were fifteen completed local model calls, four official-index searches and seven source reads. Those are investigation events, not seven security experiments. Excerpts are incomplete and vendor examples are not universal deployment requirements.

The new contribution is the end-to-end identity/authorization journey. Background processing and analytics reuse the acceptance-boundary lesson of the December 12 issue; they are conceptual connections rather than new RabbitMQ or PostHog implementations.

## Accepted distinctions and rejected overreach

- OIDC adds authentication to the OAuth framework; OAuth's delegated-resource role and an application's sign-in session should not be collapsed. SSO is an experience/session-sharing pattern, not a synonym for a single protocol. [R01][R02]
- OIDC using JWT data structures does not prove every access token is JWT. The statement that all JWTs are signed rather than encrypted was rejected: the quoted text was scoped to the guide's Auth0 signed-token path. Parsing untrusted claims is different from relying on validated claims. [R02][R03]
- The intended resource API validates its access-token contract, audience and permissions. A login token is not automatically an API credential. A valid signature by itself is not a complete authorization policy. [R04]
- PKCE protects the code-redemption relationship for the documented flow; it does not replace TLS or application authorization. No browser token-storage, redirect handling, refresh rotation or complete threat model was implemented or audited. [R05]
- The logout source describes session layers, not a universal immediate-revocation guarantee. Whether an already-accepted job continues, revalidates permissions or is cancelled requires a separate application policy. [R06]
- The Okta organization-server issuer URL was not accepted as a generic custom-API default: adjacent text says those tokens are for Okta to consume. The actual configured authorization server matters. The sample's lifetime and issuer checks are useful evidence, but its audience check is explicitly deferred; do not copy the intermediate false setting as a complete validator. A two-minute clock-skew sample is not a universal mandate. RS256 is a signing algorithm, not payload encryption. [R07]

## Open production gates

No genuine login, identity-provider account, token exchange, JWT verification code, custom API, worker, analytics or logout integration was exercised. No real token or credential was collected. Signing-key rotation, issuer discovery, multi-tenant trust, token storage, refresh tokens, revocation, replay handling and detailed authorization policies remain implementation-specific acceptance work. This report is not a complete production security checklist.

Security-critical examples should be implemented through the supported provider/library integration and tested against the actual application's issuer, resource, permissions and session model. Neither source counts nor the website test suite establish that such an integration is secure.

## Reading and privacy

Source metadata records the response hashes, capture times and excerpt limits. Private source text caches, authorization records, quota observations, investigator receipts and control logs are excluded from the public package. Reading pages run no JavaScript, external fonts or analytics; GitHub Pages still receives normal hosting requests.
