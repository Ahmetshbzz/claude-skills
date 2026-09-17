---
name: auth
description: Use when working on authentication, sessions, OAuth/OIDC, passkeys, MFA, authorization, SSO, or SCIM.
---

# Auth — Senior Identity & Access Playbook

Design and review **production** identity systems for multi-tenant applications. Authentication proves identity; authorization decides access; both fail closed. For authorized attack simulation use the `security` skill. Open the matching `references/` file for protocol detail. This skill composes with **`nextjs`**, **`go-backend`**, and **`postgres`**. Verify standards against current primary specifications; never call a system secure without flow tests and a threat model.

## Review baseline — verify the deployed versions

| Thing | Value |
|---|---|
| Authorization framework | OAuth 2.1 remains an Internet-Draft; combine the pinned draft with published OAuth security RFCs and provider metadata |
| Identity | **OpenID Connect** on top of OAuth2; ID token = authentication, access token = authorization (never swap them) |
| JWT | follow **RFC 8725**: allowlist algorithms, reject `none`, validate issuer/audience/time and token type; use DPoP only when sender-constraining is required and supported |
| Passwordless | **Passkeys / WebAuthn (FIDO2)** are the direction — phishing-resistant; TOTP as a fallback factor |
| Passwords | **Argon2id**, NIST SP 800-63B-4 (no composition rules, no forced rotation, breach-check) |
| Web token storage | **`HttpOnly; Secure; SameSite` cookies** — never `localStorage` |
| Library/provider | Select from installed compatibility, security posture, tenancy, protocol, compliance, migration, and operating requirements; verify current project status |

## Non-negotiable rules

1. **Deny by default; authorize at the resource, not just the route.** Every request starts forbidden. `GET /documents/123` must verify the caller may see *that* document (ownership/tenant/role) — never query by id alone. This kills IDOR / broken object-level authorization.
2. **Tenant isolation is explicit and layered.** Put `tenant_id` in the token/session; scope every query `WHERE tenant_id = $1 AND ...`; back it with Postgres **RLS** (`FORCE`, `SET LOCAL`) as defense-in-depth (see `postgres`). Never trust a client-supplied tenant id.
3. **Use Authorization Code + PKCE for browser/native interactive OAuth flows.** Apply the exact redirect rules and client type from the provider/spec. Bind the authorization response to the initiating browser with `state` or another proven mechanism; validate OIDC `nonce` when one was sent.
4. **Validate JWTs strictly** (RFC 8725): bind algorithms and keys to the expected token type, verify signature, issuer, audience, time claims, and authorization context. Derive lifetimes and refresh strategy from the threat model, revocation requirement, client type, and provider capabilities.
5. **Tokens never in browser storage readable by JavaScript.** Web sessions use hardened cookies where the architecture permits. SameSite is one layer, not complete CSRF protection; review origin checks and use synchronizer/double-submit tokens where required. Regenerate the session id on privilege changes.
6. **`proxy.ts`/middleware is not an auth boundary** (CVE-2025-29927). Re-verify the session inside every page/Server Action/route handler / API endpoint.
7. **Hash passwords with Argon2id** (memory-hard params); never store/log plaintext or reversible secrets; check new passwords against a breach corpus (HIBP k-anonymity) at set-time; follow NIST 800-63B-4 (8/15-char minimums, allow long passphrases, no composition/rotation rules).
8. **No secrets in code or logs.** Secrets from a vault/env; redact in logs; rotate `client_secret`/signing keys on a schedule and on suspected compromise.
9. **Validate all external input** (token claims, form/callback params) before use; prefer phishing-resistant factors (passkeys) for AAL2 and step-up for sensitive actions.

## Operating defaults

- **Web app + API split (Next.js + Go):** Next holds an `HttpOnly` session cookie; the browser never sees the raw API JWT. Next's server side issues/forwards a short-lived JWT to the Go API on a back-channel call; the Go API validates it (JWKS, `iss`/`aud`/`exp`/`jti`, tenant claim).
- **Token type:** short-lived JWT for stateless API scaling; for instant revocation keep a `jti` denylist (logout/suspend) or use opaque tokens + introspection for privileged paths.
- **AuthZ model:** RBAC for simple product roles; **ReBAC (OpenFGA)** for sharing/hierarchies; ABAC/Cedar for attribute/context rules. Tenant-scoped roles (a user is admin in tenant A, viewer in B) — put roles for the *current* tenant in the token; re-issue on tenant switch.
- **Enterprise:** OIDC SSO first when compatible, add SAML 2.0 when required, and use SCIM or another lifecycle integration when the customer's provisioning/offboarding controls require it. Treat SCIM delivery as eventually consistent and revoke access through an independent authoritative path.
- **MFA:** passkeys preferred; TOTP + single-use recovery codes (bcrypt-hashed) as fallback; step-up (re-auth / `acr`) for high-risk operations.

## Avoid (anti-patterns)

| Anti-pattern | Do instead |
|---|---|
| Querying by id without authz (`WHERE id=$1`) | object-level check: `WHERE id=$1 AND tenant_id=$2 AND owner=$3` |
| Tokens in `localStorage`/`sessionStorage` | `HttpOnly; Secure; SameSite` cookies |
| Implicit grant / ROPC | Authorization Code + PKCE |
| `alg:none`, unvalidated `alg`/`aud`/`iss` | strict JWT validation (RFC 8725) |
| Auth only in middleware/`proxy.ts` | re-verify in each page/action/route/API |
| Lifetimes copied from a generic table | Threat-modeled lifetime, revocation, rotation, reuse detection, and outage behavior |
| Trusting client-supplied `tenant_id` | derive from validated token; enforce with RLS |
| Open redirect on `redirect_uri` | exact-match registered URIs |
| Unbound authorization response / unchecked OIDC nonce | Proven response binding; send and validate nonce for applicable OIDC flows |
| Plaintext/weak password hashing (MD5/SHA1) | Argon2id; breach-check at set-time |
| Library chosen from a stale recommendation | Verify current maintenance, advisories, compatibility, data model, and exit plan |

## Reference map

All files in `references/`, each with a table of contents.

- **`oauth-oidc.md`** — OAuth 2.1 mandates, Authorization Code + PKCE / client-credentials / device flows, OIDC ID-token vs access-token, claims & validation, discovery, FAPI 2.0.
- **`tokens-and-sessions.md`** — JWT structure + RFC 8725, JWKS rotation, DPoP, opaque vs JWT, sessions vs JWT, secure cookies, CSRF, token lifetimes + refresh rotation.
- **`passwords-and-passwordless.md`** — passkeys/WebAuthn ceremonies, platform vs roaming, TOTP, recovery codes, step-up, Argon2id + NIST 800-63B-4 + breach checking.
- **`authorization-models.md`** — RBAC/ABAC/ReBAC, OPA/Cedar/OpenFGA, deny-by-default enforcement, multi-tenant authz + Postgres RLS.
- **`sso-and-provisioning.md`** — SAML 2.0 vs OIDC federation, SCIM vs JIT, enterprise onboarding.
- **`build-vs-buy-and-vulnerabilities.md`** — Better Auth / Clerk / WorkOS / Ory / Keycloak / Zitadel / Auth0 trade-offs; common auth vulnerabilities to design against.

## When the answer isn't here

For exact protocol detail consult the source (datatracker.ietf.org RFCs, openid.net, w3.org/webauthn, OWASP cheat sheets) or Context7. To *test* the auth you build, use the `security` skill; for tenancy at the DB layer, the `postgres` skill.
