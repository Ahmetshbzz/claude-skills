# Build vs Buy & Vulnerabilities

## Contents
- Self-hosted libraries
- Managed / self-hosted identity servers
- Decision matrix
- Common vulnerabilities

## Self-hosted libraries (Next.js)

- **Better Auth** — evaluate its current stable release, advisories, adapters, tenancy semantics, protocol coverage, migration path, and operational ownership against the repository.
- **Auth.js** — evaluate the installed/current release, official maintenance statement, framework compatibility, advisories, and migration cost. Do not rely on an unverified lifecycle label.
- **Lucia v3** — a session-management primitive (not a full auth lib); use as a building block for full control.

## Managed / self-hosted identity servers

| Option | Type | Best for |
|---|---|---|
| **WorkOS** | managed | B2B enterprise SSO (SAML+OIDC) + Directory Sync (SCIM); generous free tier; not a full session layer |
| **Clerk** | managed | B2C, fastest to ship, great Next.js DX; per-MAU pricing; data off-prem |
| **Ory** (Hydra/Kratos/Keto) | self-host / managed | Go-native, modular, max flexibility; more wiring |
| **Zitadel** | self-host / managed | Go, multi-tenant first-class; **now AGPL** — check license implications |
| **Keycloak** | self-host | most feature-complete OSS IAM (OIDC/SAML/LDAP); Java, heavier ops |
| **Auth0** | managed | compliance-heavy (HIPAA/SOC2), teams without auth expertise |

Decision (Go + Next.js multi-tenant SaaS):
```
Enterprise SSO/SCIM now      → compare managed enterprise identity providers and session-layer integration
Self-hosted, Go team, control → Ory or Zitadel (check AGPL)
Compliance-critical managed   → Auth0
B2C, ship fast, <50K MAU      → Clerk
New self-hosted Next.js       → evaluate maintained libraries against the concrete threat and data model
```
Don't roll your own OAuth/OIDC server or password reset/email-verification flows from scratch — use a vetted library/provider and own only your domain-specific authz.

## Common vulnerabilities (design against)

- **Broken authentication** — rate-limit + lockout (per-account, not just per-IP); high-entropy session ids; invalidate server-side on logout.
- **JWT pitfalls** — `alg:none`, RS256→HS256 confusion, missing `aud`/`iss`/`exp` checks, `kid`/`jku` injection. Strict validation (RFC 8725).
- **Open redirect** on `redirect_uri` — exact-match registered URIs only.
- **Missing `state`/`nonce`** — CSRF / ID-token replay. Always set and verify.
- **IDOR / broken object-level authz** — never query by id alone; check ownership/tenant per object.
- **Session fixation** — regenerate session id on privilege change; never accept client-supplied session ids.
- **Mix-up attacks** (multi-AS) — distinct redirect URIs per AS and/or validate `iss` (RFC 9207).
- **Middleware-only auth** — CVE-2025-29927; re-verify in every page/action/route.

Map work to OWASP ASVS V2 (authentication), V3 (session), V4 (access control), V6 (cryptography). To actively test these, use the `security` skill.
