# Incident Response, Vuln Management & Crypto

## Contents
- Incident response (NIST SP 800-61r3)
- Vulnerability management
- Cryptography best practices
- Secrets management
- OAuth2 / OIDC pitfalls
- NIST SP 800-53 control families

## Incident response (NIST SP 800-61r3)

Rev. 3 is a CSF 2.0 Community Profile, not a renamed copy of the Rev. 2 four-phase lifecycle. Govern, Identify, and Protect support preparation and continuous improvement; incident activity centers on Detect, Respond, and Recover, with lessons feeding all functions. Build organization-specific roles, authorities, communications, evidence handling, legal/regulatory decisions, containment playbooks, recovery criteria, and exercises from the profile and supplemental resources.

Map observed behavior to ATT&CK only when supported; an ATT&CK match does not establish attribution. Use CISA and vendor evidence for active campaigns and the NIST 800-53 IR family where the selected control baseline applies.

## Vulnerability management

Risk-based prioritization:
1. **CISA KEV** catalog first — anything listed is confirmed exploited in the wild; treat as urgent. BOD 26-04 supersedes BOD 22-01 for US federal risk-based security update prioritization; civilian programs can use the same KEV-first principle.
2. CVSS base severity as one technical input, never as business risk by itself.
3. Environmental/temporal modifiers (asset criticality, exploitability).
4. **SSVC** for nuanced triage decisions.
5. Patch within defined SLAs (e.g. Critical 24–72h, High 30d).
Scanners (Nessus/Qualys/Rapid7) identify candidates — a starting point, not a complete picture. Add SBOM + SCA for supply-chain (OWASP A03:2025).

## Cryptography best practices

| Use | Recommended | Avoid |
|---|---|---|
| Symmetric | AES-256-GCM, ChaCha20-Poly1305 | DES, 3DES, RC4, AES-ECB |
| Key exchange | ECDH (X25519, P-256), RSA-4096 | RSA-1024 |
| Signatures | Ed25519, ECDSA P-256, RSA-PSS | RSA PKCS#1 v1.5 (new systems) |
| Password hashing | **Argon2id** (then bcrypt/scrypt) | MD5, SHA-1, unsalted SHA-256 |
| TLS | 1.3, 1.2 (strong ciphers) | 1.0/1.1, SSL 2/3 |
| Integrity hashing | SHA-256, SHA-3 | MD5, SHA-1 |

## Secrets management

Never hardcode secrets. Use a vault (HashiCorp Vault, AWS/Azure secret managers) or mounted files; rotate on a cadence and immediately on suspected compromise; least-privilege access per service. Scan repos in CI with `trufflehog`/`gitleaks`. Never log secrets.

## OAuth2 / OIDC pitfalls

- **Implicit grant** and **ROPC** — deprecated; use Authorization Code **+ PKCE** (RFC 7636) for all public clients (SPA/mobile); reject token requests missing `code_verifier` when a challenge was present.
- **Open redirect** on the redirect URI → token theft; strictly allowlist.
- **CSRF** on the authorization endpoint → enforce `state`.
- **Token replay** → sender-constrained tokens (mTLS or DPoP, RFC 9449).
- **JWT** → validate `alg` server-side, never accept `alg:none`, prevent RS256→HS256 confusion; validate `iss`/`aud`/`exp`/`iat`. OIDC for authn/SSO, OAuth2 for API authz.

## NIST SP 800-53 control families

Rev 5.2.0 (Aug 2025) — 20 families; the control catalog for federal systems, widely used commercially. Key families include **AC**, **IA**, **AU**, **CA**, **CM**, **IR**, **RA**, **SA**, **SC**, **SI**, and **SR**. CA-8 calls for penetration testing on organization-defined systems/components at an organization-defined frequency when that control is selected and tailored into the applicable baseline. A pentest does not by itself satisfy the whole assessment/control program.
