# OAuth 2.1 & OpenID Connect

## Contents
- OAuth 2.1 mandates
- Authorization Code + PKCE
- Client credentials (M2M)
- Device flow
- OIDC: ID vs access token
- ID token validation
- Discovery
- FAPI 2.0

## OAuth 2.1 mandates

OAuth 2.1 is an Internet-Draft, not an RFC. Use it as consolidation guidance alongside published RFCs such as OAuth 2.0 Security Best Current Practice; verify the current draft revision and provider behavior. Source: [OAuth 2.1 draft history](https://datatracker.ietf.org/doc/draft-ietf-oauth-v2-1/history/).

| Requirement | 2.1 |
|---|---|
| PKCE | **MUST** for all authorization-code clients |
| Redirect URI | **exact string match** (except loopback port) |
| Implicit grant (`response_type=token`) | **removed** |
| ROPC (password grant) | **removed** |
| Bearer token in query string | **prohibited** |
| Refresh tokens (public clients) | rotation or sender-constraining required |

## Authorization Code + PKCE

```
verifier  = base64url(random 32+ bytes)            # 43–128 chars
challenge = base64url(SHA256(verifier))
state     = random response binding; nonce = random when sent in OIDC

GET /authorize?response_type=code&client_id=…&redirect_uri=EXACT
   &scope=openid profile&state=…&code_challenge=…&code_challenge_method=S256
→ user authenticates/consents →
redirect: /callback?code=…&state=…       # verify the chosen response-binding mechanism
POST /token  grant_type=authorization_code&code=…&redirect_uri=EXACT
   &client_id=…&code_verifier=VERIFIER   # AS checks SHA256(verifier)==challenge
→ { access_token, token_type, expires_in, refresh_token, id_token }
```
The `code_verifier` never travels in the browser redirect — only the hash does. This defeats authorization-code interception.

## Client credentials (M2M)

```
POST /token
Authorization: Basic base64(client_id:client_secret)
grant_type=client_credentials&scope=api:read
```
No user is represented. Select client authentication independently from sender-constrained access tokens: private-key JWT or mTLS can authenticate the client; DPoP or mTLS can bind access tokens. Do not describe a DPoP proof as a client assertion.

## Device flow (RFC 8628)

For CLIs / TVs / input-constrained devices: device gets a `device_code` + `user_code` + `verification_uri`, shows the code, polls `/token` with `grant_type=urn:ietf:params:oauth:grant-type:device_code` until authorized; on `slow_down`, increase the interval.

## OIDC: ID vs access token

| | ID token | Access token |
|---|---|---|
| Purpose | proof of authentication | authorization to call an API |
| Audience | the client (`client_id`) | the resource server |
| Consumer | the client app | your API |
| Rule | never send to your API | never use to identify the user |

Never pass an ID token to an API as its access credential. Do not derive an interactive user's authenticated identity from an arbitrary OAuth access token; validate the explicit identity/session protocol and its issuer, audience, and token-type contract.

## ID token validation

Required claims: `iss`, `sub`, `aud` (must contain `client_id`), `exp`, `iat`, `nonce` (if sent), `auth_time` (if `max_age`). RP validation: exact `iss` match → `aud` contains `client_id` → verify JWS signature via `jwks_uri` → `alg` is expected → `exp` not past → `iat` within skew → `nonce` matches → `acr` if step-up requested.

## Discovery

`GET https://idp/.well-known/openid-configuration` → `issuer`, `authorization_endpoint`, `token_endpoint`, `jwks_uri`, supported types/algs (RS256 required). Validate the returned `issuer` exactly matches the requested URL.

## FAPI 2.0

The Financial-grade API profile adds controls such as **PAR (RFC 9126)**, sender-constrained tokens, authorization-code flows, and strict issuer validation. Select the applicable OAuth/OIDC/FAPI profile from the threat model, ecosystem mandate, regulator, provider support, and interoperability tests; do not assume one profile is sufficient from application category alone.
