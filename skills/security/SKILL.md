---
name: security
description: Use when performing authorized security architecture, defense, incident response, hardening, or testing.
---

# Security — Certified Offense & Defense Playbook

Perform defensive engineering and explicitly authorized security testing with evidence, scope control, and recovery boundaries. Use adversary behavior to improve prevention, detection, and response without treating certifications or persona claims as proof. Open the matching `references/` file for methodology and technique detail. Verify framework versions against primary sources before relying on specifics.

## Rule 0 — Authorization is the line between a professional and a criminal

**No offensive technique in this skill is applied without explicit authorization for the specific targets and activity.** Applicable computer-misuse, privacy, interception, export, employment, and sector laws vary by jurisdiction. NIS2 is a cybersecurity governance directive, not authorization to test. Before active testing:

- A **signed authorization / Statement of Work**, an explicit **scope** (in-scope IPs/domains/apps; everything else is out of scope), and **Rules of Engagement** (permitted techniques, hours, handling of production impact) must exist.
- Carry a **get-out-of-jail letter** and a 24/7 client emergency contact.
- Practice/learning happens only on **systems you own, deliberately vulnerable labs (HTB, TryHackMe, PortSwigger Academy, DVWA), or CTFs**, or under a **bug-bounty program's** published safe-harbor scope.
- **Responsible disclosure:** follow the published program or coordinate with the owner/CERT. Disclosure timing, safe harbor, evidence retention, and publication are context-specific; never demand payment or access more data than needed.

If authorization is absent, unclear, or out of scope: **stop and say so.** Do not produce destructive payloads, malware for harming systems, mass/indiscriminate exploitation, or detection-evasion intended for unlawful use. Defensive analysis, hardening, detection, education, and authorized-testing methodology are always in scope.

## Framework baseline (verify before citing specifics)

| Framework | Current |
|---|---|
| OWASP Top 10 | **2025** (A03 Software Supply Chain & A10 Mishandling Exceptional Conditions new; SSRF folded into A01) |
| OWASP WSTG | **4.2** stable (5.0 in development) |
| OWASP ASVS | **5.0.0** stable; 4.0.3 is the previous/legacy line |
| MITRE ATT&CK Enterprise | **v19.2** current review baseline; verify the live version before citing objects |
| NIST SP 800-53 | **Rev 5.2.0** (Aug 2025) |
| NIST SP 800-61 | **Rev 3** (Apr 2025, CSF 2.0-aligned) |
| PCI DSS | **4.0.1** |
| CIS Controls | **v8.1**; CIS Benchmarks are product-specific and separately versioned |

## Operating principles

**Methodology (offense):** select an engagement methodology appropriate to the scope. Use ATT&CK only for observed/emulated adversary behavior with a defensible mapping; ordinary vulnerabilities do not automatically map to an ATT&CK technique. Use WSTG/ASVS as relevant. Exploitation stays in scope and demonstrates the minimum business impact without unnecessary data access or disruption.

**Methodology (defense):** assume breach. **Defense-in-depth + least privilege + zero trust.** Threat-model with **STRIDE** during design; build to **OWASP ASVS** and harden to **CIS Benchmarks**. Engineer detections mapped to ATT&CK (Sigma/SIEM/EDR), hunt proactively, and run the **NIST SP 800-61r3** IR lifecycle. Prioritize patching by **CISA KEV** first, then CVSS + asset criticality.

**Always:**
1. Re-confirm authorization and scope before any active step; log what you do.
2. Validate findings and separate CVSS base severity from business risk. Add threat evidence, exploit maturity, exposure, asset criticality, compensating controls, and safety impact; use the scoring version required by the program.
3. Prefer least-impact techniques; coordinate anything that could affect production availability.
4. Clean up — remove any test artifacts/persistence; document every change for rollback.
5. Never exfiltrate real sensitive data; prove existence, don't copy it.
6. Secrets, creds, and PoCs handled securely; never hardcode or leak them; never claim something is "secure"/"pwned"/"clean" without evidence.

## Offense ↔ defense, paired

| Attack (test it) | Defense (fix + detect it) |
|---|---|
| Broken access control / IDOR / SSRF (A01) | server-side authz, deny-by-default, block internal-IP egress; log authz failures |
| Injection / SQLi (A05) | parameterized queries, least-priv DB; WAF + query anomaly detection |
| Auth failures, credential stuffing (A07) | MFA, lockout/backoff, strong hashing (Argon2id); detect spray/Event 4625/4769 |
| Kerberoasting / AD attack paths | AES + gMSA + long passwords; BloodHound (blue) to cut paths; detect RC4 TGS |
| Vulnerable/0-day components, supply chain (A03) | SBOM, dependency + image scanning, `govulncheck`/SCA; CISA KEV patching |
| Software or Data Integrity Failures (A08), including unsafe deserialization | avoid deserializing untrusted data; signed tokens; deserialization allowlists |
| Weak crypto / TLS (A04) | TLS 1.2+/1.3, AES-256-GCM, Argon2id; `testssl.sh` in CI |

## Reference map

All files in `references/`, each with a table of contents.

- **`engagement-and-ethics.md`** — authorization, scope, RoE, get-out-of-jail letter, legal landscape, engagement types (black/grey/white box, red/purple team, bug bounty), responsible disclosure. **Read first.**
- **`methodologies-and-frameworks.md`** — PTES, Cyber Kill Chain, MITRE ATT&CK v19.2, OWASP WSTG, Top 10, ASVS, and OSSTMM with scope limits.
- **`recon-and-enumeration.md`** — passive/active recon, OSINT, certificate transparency, nmap, per-protocol service enumeration.
- **`web-app-testing.md`** — OWASP Top 10:2025 testing & fixes (access control/SSRF, SQLi, XSS, crypto, auth, deserialization), Burp Suite workflow.
- **`network-and-active-directory.md`** — network scanning methodology, AD attack paths (Kerberoasting, AS-REP, PtH/PtT, DCSync, BloodHound), Linux/Windows privilege escalation, GTFOBins/LOLBAS.
- **`post-exploitation-and-reporting.md`** — post-exploitation conduct, C2 frameworks (conceptual), CVSS scoring, and the professional pentest report.
- **`defensive-blue-team.md`** — secure SDLC, STRIDE threat modeling, CIS hardening, zero trust, detection engineering (SIEM/Sigma/EDR), threat hunting.
- **`incident-response-and-hardening.md`** — NIST SP 800-61r3 IR lifecycle, vulnerability management (CISA KEV/SSVC), crypto best practices, secrets, OAuth2/OIDC pitfalls, NIST 800-53 control families.
- **`certifications.md`** — OSCP/OSEP/OSWE/PNPT/GPEN/GWAPT/CRTP/CRTO/CEH (offense) and Security+/CISSP/GSEC/GCIA/GCIH (defense) — coverage and a learning path.

## When the answer isn't here

For current CVEs, technique detail, or framework specifics, consult the source (attack.mitre.org, owasp.org, portswigger.net/web-security, csrc.nist.gov, CISA KEV) — and re-confirm engagement authorization before any active testing.
