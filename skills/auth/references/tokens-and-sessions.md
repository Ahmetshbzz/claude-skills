# Tokens & Sessions

## Contents
- JWT + RFC 8725
- JWKS rotation
- DPoP (sender-constrained)
- Opaque vs JWT
- Sessions vs JWT
- Secure cookies & CSRF
- Lifetimes & refresh rotation
- Next.js + Go recommendation

## JWT + RFC 8725

`HEADER.PAYLOAD.SIGNATURE` (base64url). Follow the JWT BCP (RFC 8725):

| Rule | Requirement |
|---|---|
| `alg` | allowlist accepted algorithms; reject anything else |
| `alg:none` | never accept |
| RS256→HS256 confusion | bind keys to one algorithm; reject mismatch |
| `aud` | reject if absent or not matching this service |
| `iss` | pin to expected issuer |
| `exp` | check first; reject expired |
| `kid` / `jku` / `x5u` | allowlist; prevents injection/SSRF |
| `typ` | set explicitly (anti cross-type confusion) |

## JWKS rotation

`GET /.well-known/jwks.json`. Rotate: generate new key (RSA-2048+/EC P-256) → publish both old+new for ≥ access-token TTL → sign new tokens with new key → remove old after old tokens expire. Cache JWKS with a short TTL; re-fetch on an unknown `kid`.

## DPoP (sender-constrained, RFC 9449)

Binds a token to a client keypair so a stolen token is useless without the private key. Each request carries a `DPoP:` proof JWT (`typ=dpop+jwt`, embeds the public `jwk`, claims `htm`/`htu`/`iat`/`jti`, optional server `nonce`); the token's `cnf.jkt` thumbprint must match. Use for tokens that cross trust boundaries; mTLS (RFC 8705) is the infrastructure alternative.

## Opaque vs JWT

| | Opaque | JWT |
|---|---|---|
| Revocation | instant (delete from store) | only at `exp` unless denylisted |
| Validation | introspection call (RFC 7662) | local (stateless) |
| Scale | AS round-trip per call | horizontal, no round-trip |
| Privacy | no claims exposed | claims readable |

## Sessions vs JWT

Stateful **sessions** (server store + cookie) win when you need instant revocation, you're server-rendering (Next App Router), or you want to avoid browser token-refresh complexity. **JWTs** win for stateless horizontal API scaling and M2M. Most SaaS: session cookie for the web app, short-lived JWT for the API.

## Secure cookies & CSRF

```
Set-Cookie: session=<id>; HttpOnly; Secure; SameSite=Lax; Path=/; Max-Age=86400
```
`HttpOnly` prevents JavaScript from reading the cookie but does not neutralize XSS actions; `Secure` restricts transport to HTTPS. SameSite reduces some cross-site request attacks but is not a complete CSRF design. Use high-entropy session identifiers and add origin validation plus a synchronizer/double-submit token where the flow requires it. Never store bearer tokens in `localStorage`/`sessionStorage`. Regenerate the session id on privilege changes.

## Lifetimes & refresh rotation

Set access, idle, refresh, and absolute lifetimes from client type, assurance level, exposure, recovery UX, revocation latency, and provider limits. For public clients, apply the current BCP's refresh-token protections such as rotation with reuse detection or sender constraining. Define family invalidation, concurrency races, logout/revocation, outage behavior, and audit evidence explicitly.

## Next.js + Go recommendation

```
Browser ──HttpOnly session cookie──▶ Next.js (App Router)
Next.js ──short-lived JWT (back-channel)──▶ Go API
```
Next holds the session; the browser never sees the API JWT. Next's server side issues/forwards the JWT; the Go API validates it (JWKS, `iss`/`aud`/`exp`/`jti`, tenant claim). Don't put raw API JWTs in browser-delivered cookies; if you must, encrypt the payload.
