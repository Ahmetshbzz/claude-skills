# Auth Research — Sources & Confidence

Evidence base for `../../skills/auth/`. Researched May 2026 against standards bodies. Scope: **building** auth (identity engineering) — for offensive testing see the `security` skill.

## Confidence summary

**High confidence (verified):**
- OAuth 2.1 = draft-ietf-oauth-v2-1 (~draft-15, Mar 2026), not yet RFC; mandates PKCE, exact redirect match, removes implicit + ROPC, bans tokens in query strings.
- OIDC core (ID vs access token, claims, validation, discovery); FAPI 2.0 Final (Feb 2025; PAR + sender-constrained).
- JWT BCP **RFC 8725**; **DPoP RFC 9449**; device grant **RFC 8628**; revocation **RFC 7009**; introspection **RFC 7662**; mTLS **RFC 8705**; OAuth security BCP **RFC 9700**; mix-up `iss` **RFC 9207**.
- WebAuthn L3 (W3C CR, May 2026); passkeys/FIDO2 ceremonies; TOTP RFC 6238.
- **NIST SP 800-63B-4** (Final, 2025): 8/15-char minimums, ≥64 max, no composition rules, no forced rotation, breach-check, phishing-resistant at AAL2.
- Argon2id params (OWASP); HIBP k-anonymity breach check.
- RBAC/ABAC/ReBAC; OpenFGA (CNCF), Cedar, OPA.
- SAML 2.0 vs OIDC; SCIM RFC 7643/7644 vs JIT.
- Secure-cookie attributes; `localStorage` token risk; session fixation; **CVE-2025-29927** (Next.js middleware auth bypass — don't rely on middleware/proxy for authz).
- Library landscape: **Better Auth** (best for new self-hosted Next.js), **Auth.js v5 in maintenance mode**, Clerk/WorkOS/Ory/Zitadel(AGPL)/Keycloak/Auth0 trade-offs.

**Opinion (grounded):**
- Session cookie for web app + short-lived JWT for API (the Next.js + Go split).
- ReBAC/OpenFGA for sharing/hierarchy; RBAC for simple roles.
- WorkOS + Better Auth as the pragmatic enterprise path; don't roll your own OAuth server.

**Unverified / verify before relying:**
- Exact current versions: Better Auth, OpenFGA, Zitadel license details, Stytch pricing.
- OAuth 2.1 RFC finalization date (still a draft).
- WebAuthn L3 promotion from CR.

## Key sources

[OAuth 2.1 draft](https://datatracker.ietf.org/doc/draft-ietf-oauth-v2-1/) · [oauth.net/2.1](https://oauth.net/2.1/) · [RFC 8725 JWT BCP](https://datatracker.ietf.org/doc/html/rfc8725) · [RFC 9449 DPoP](https://datatracker.ietf.org/doc/html/rfc9449) · [RFC 8628 device](https://datatracker.ietf.org/doc/html/rfc8628) · [OIDC Core](https://openid.net/specs/openid-connect-core-1_0.html) · [FAPI 2.0](https://openid.net/specs/fapi-security-profile-2_0-final.html) · [WebAuthn L3](https://www.w3.org/TR/webauthn-3/) · [NIST 800-63B-4](https://pages.nist.gov/800-63-4/sp800-63b.html) · [OWASP cheat sheets](https://cheatsheetseries.owasp.org/) (Password Storage, Session Management, OAuth2, Authorization, IDOR) · [OpenFGA](https://openfga.dev) · [Better Auth](https://better-auth.com)

## Honesty note

No auth system was deployed or tested during research. The skill requires validating each flow and threat-modeling before claiming "secure", and never logging secrets/tokens.
