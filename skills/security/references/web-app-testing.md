# Web Application Testing (OWASP Top 10:2025)

## Contents
- Tooling: Burp Suite
- A01 Broken Access Control / SSRF
- A05 Injection (SQLi)
- XSS
- A04 Cryptographic Failures
- A07 Authentication Failures
- A08 Software or Data Integrity Failures

Test against WSTG; map findings to ATT&CK; for each finding give reproduction, impact, CVSS, and the fix. Authorized scope only.

## Tooling: Burp Suite

Professional standard. Proxy (intercept/modify), Repeater (replay), Intruder (parameterized fuzzing/brute), Scanner (Pro, automated), Collaborator (Pro, out-of-band for blind SSRF/SQLi/XXE), BApp extensions (AuthMatrix, Turbo Intruder). PortSwigger's Web Security Academy is the canonical free lab + reference.

## A01 Broken Access Control / SSRF

Failure to enforce what an authenticated user may do. **Test:** manipulate object IDs (IDOR), attempt horizontal (peer data) and vertical (admin functions) escalation, force-browse hidden routes, confirm checks are **server-side** not just UI. **SSRF** (now under A01): supply URLs that make the server fetch internal targets — cloud metadata `169.254.169.254`, `localhost`, RFC1918; bypasses use alt IP encodings (`2130706433`, `0x7f000001`), `http://evil@127.0.0.1/`, DNS rebinding, open redirectors on allowlisted hosts. **Fix:** deny-by-default, enforce authz server-side, indirect reference maps, allowlist + block internal-IP egress for user-supplied URLs, network segmentation.

## A05 Injection (SQLi)

Untrusted input alters a query. Types: in-band (union/error), blind boolean, blind time-based (`SLEEP`/`WAITFOR`), out-of-band (OAST via Collaborator), second-order. **Test:** find input vectors (params, headers, cookies, JSON); send `'` and watch for errors/behavior change; `' OR '1'='1` vs `' AND '1'='2`; `UNION SELECT NULL,...` for column count; `sqlmap` with non-destructive, authorized settings. **Fix:** parameterized queries / prepared statements everywhere; ORMs that parameterize; least-privilege DB account; input validation as secondary defense; never surface DB errors.

## XSS

Reflected (payload in request reflected to victim), Stored (persisted, runs for viewers), DOM-based (entirely client-side). **Test:** `<script>`, event handlers (`onerror`, `onmouseover`), `javascript:` URIs across all vectors including headers, JSON fields, upload filenames; context-specific escaping bypass (PortSwigger labs). **Fix:** context-aware output encoding (HTML/JS/CSS/URL), Content-Security-Policy as defense-in-depth, `HttpOnly`+`Secure` cookies, frameworks that auto-escape.

## A04 Cryptographic Failures

**Test:** cleartext transport (HTTP, missing HSTS); weak TLS (1.0/1.1, RC4/DES/NULL) and cert issues via `testssl.sh`/`sslyze`; weak password hashing (MD5/SHA-1); weak RNG; secrets in source control. **Fix:** TLS 1.2 min (prefer 1.3), strong ciphers, HSTS; Argon2id/bcrypt/scrypt for passwords; AES-256-GCM at rest; KMS/Vault for keys.

## A07 Authentication Failures

**Test:** default creds; username enumeration (response differences); brute/spray without lockout (`hydra`, Burp Intruder); insecure password-reset (predictable/reusable tokens, user-controlled params); MFA bypass (response tampering, races); session-token entropy (Burp Sequencer); JWT attacks — `alg:none`, RS256→HS256 key confusion, weak secret cracking. **Fix:** MFA, lockout with backoff, generic errors, cryptographically random tokens, short-lived signed JWTs with verified `alg`, OAuth2 + PKCE.

## A08 Software or Data Integrity Failures

Deserializing untrusted data → object injection / RCE (Java `ysoserial`, PHP object injection, Python pickle, .NET `BinaryFormatter`). **Test:** spot serialized blobs (Java `rO0AB`, PHP `O:`), modify type/structure, use gadget chains in authorized labs. **Fix:** don't deserialize untrusted data; prefer JSON/XML with strict schemas; sign data for integrity; allowlist permitted types. Also covers software-update/CI integrity — verify signatures, lock dependencies.
