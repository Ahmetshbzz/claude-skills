# Sources and confidence

Last primary-source review: 2026-08-27. OAuth 2.1 remained an Internet-Draft. Distinguish draft guidance from published RFC requirements and verify provider behavior.

## Primary sources

- [OAuth 2.1 draft history](https://datatracker.ietf.org/doc/draft-ietf-oauth-v2-1/history/) — draft status and current revision.
- [RFC 9700 OAuth security BCP](https://www.rfc-editor.org/rfc/rfc9700.html) — current OAuth security practices.
- [OpenID Connect Core](https://openid.net/specs/openid-connect-core-1_0.html) — authentication protocol semantics.
- [RFC 8725 JWT BCP](https://www.rfc-editor.org/rfc/rfc8725) — JWT validation and algorithm controls.
- [RFC 9449 DPoP](https://www.rfc-editor.org/rfc/rfc9449) — sender-constrained token proof, distinct from client authentication.
- [NIST SP 800-63B](https://pages.nist.gov/800-63-4/sp800-63b.html) — authenticator and lifecycle guidance.
- [WebAuthn Level 3](https://www.w3.org/TR/webauthn-3/) — passkey/authenticator protocol.
- [OWASP Session Management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html) and [CSRF Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html) — web session defenses.

## Confidence

- High: normative requirement plus negative interoperability/security tests against the configured provider/client.
- Medium: provider documentation not yet exercised with tenant, proxy, key, and recovery policy.
- Low: token lifetime, vendor recommendation, or “secure by default” claim without threat model and runtime evidence.
- Reverify on draft/RFC, IdP, browser, SDK, key, cookie topology, and compliance-policy changes.
