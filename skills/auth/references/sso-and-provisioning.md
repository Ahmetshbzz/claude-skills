# SSO & Provisioning

## Contents
- SAML 2.0 vs OIDC federation
- SCIM vs JIT
- SCIM endpoints
- Recommendation

## SAML 2.0 vs OIDC federation

| | SAML 2.0 | OIDC federation |
|---|---|---|
| Format | XML assertions | JWT |
| Age / fit | 2005; dominant in legacy enterprise (Okta, Entra ID, Ping) | 2014; modern, mobile/SPA-friendly |
| Complexity | high (XML signing, metadata, ADFS) | lower |

For a new SaaS: implement **OIDC SSO first**; add **SAML 2.0** when an enterprise customer requires it (many large orgs still run Okta SAML). Most IdPs support both.

## SCIM vs JIT

SCIM (RFC 7643/7644) automates user lifecycle (provisioning/updates/deprovisioning) — it is not authentication. JIT provisions on first login only.

| | JIT | SCIM |
|---|---|---|
| Provisioning | at first login | proactive, before login |
| Updates | none after create | provider-driven, commonly asynchronous/eventually consistent |
| Deprovisioning | not supported | automated but subject to delivery and processing delay |
| Control value | limited lifecycle coverage | stronger lifecycle automation when monitored and reconciled |

SCIM is not mandated by SOC 2 and does not by itself prove timely revocation. Select it when customer lifecycle requirements justify it; monitor lag/failures, reconcile directories, and keep an emergency suspension path independent of SCIM delivery.

## SCIM endpoints (you expose)

```
POST   /scim/v2/Users        create
GET    /scim/v2/Users/{id}   read
PATCH  /scim/v2/Users/{id}   update (RFC 7644 SCIM PATCH Operations)
DELETE /scim/v2/Users/{id}   deprovision
GET    /scim/v2/Groups       group → tenant-role sync
```
Map SCIM groups to tenant-scoped roles; deprovisioning must immediately revoke sessions/tokens (kill sessions, add to `jti` denylist). Optional async SCIM event delivery can use the SCIM Security Event Token profile (RFC 9967); keep the synchronous RFC 7644 API as the baseline.

## Recommendation

Multi-tenant SaaS path: OIDC SSO (+ SAML on demand) for authentication, SCIM for provisioning, and tenant-scoped roles synced from IdP groups. A provider like **WorkOS** delivers SSO+SCIM quickly without building the protocols yourself (see `build-vs-buy-and-vulnerabilities.md`).
