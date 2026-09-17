# Security Research — Sources & Confidence

Evidence base for `../../skills/security/`. Researched May 2026 against authoritative standards bodies.

## Scope & framing

This material covers **authorized** security testing and defense only — the scope taught by professional certifications (OSCP/PNPT/CEH/CISSP) and documented publicly by OWASP, MITRE, NIST, and PortSwigger. Offensive techniques are described at the methodology/educational level for use under written authorization (pentest, red team, bug bounty, CTF, owned labs) and to build defenses. No destructive, mass-exploitation, malware, or unlawful-evasion content was produced. The skill makes authorization (Rule 0) non-negotiable.

## Confidence summary

**High confidence (verified on official sources):**
- Framework versions: **OWASP Top 10 2025** (A03 supply chain & A10 exceptional conditions new; SSRF→A01), **WSTG 4.2**, **ASVS 4.0.3 stable / 5.0 RC1**, **MITRE ATT&CK v19 (Apr 2026, 15 tactics, Defense Evasion split into Stealth + Defense Impairment)**, **NIST SP 800-53 Rev 5.2.0**, **NIST SP 800-61 Rev 3**, **PCI DSS 4.0.1**, **CIS v8**.
- PTES 7 phases; Cyber Kill Chain; STRIDE; CVSS v3.1 bands.
- AD attack techniques + ATT&CK IDs (Kerberoasting T1558.003, AS-REP T1558.004, DCSync T1003.006, PtH/PtT T1550, LLMNR T1557.001); BloodHound S0521.
- OWASP Top 10 testing/remediation; OAuth2/OIDC pitfalls (implicit/ROPC deprecated, PKCE, alg confusion).
- NIST 800-61r3 IR lifecycle; CISA KEV/SSVC prioritization; crypto recommendations (Argon2id, AES-256-GCM, TLS 1.3).
- Certification coverage (OSCP/OSEP/OSWE/PNPT/GPEN/GWAPT/CRTP/CRTO/CEH; Security+/CISSP/GSEC/GCIA/GCIH).
- Legal: CFAA, UK CMA, EU NIS2; responsible-disclosure norms (RFC 9116 security.txt, ~90-day window).

**Unverified / verify before relying:**
- Exact OWASP Top 10:2025 release date (edition confirmed live; date not pinned).
- NIST SP 800-115 has no revision since 2008 — supplement with PTES/WSTG for current technique guidance.
- Specific CVEs and current tool versions move constantly — check at engagement time.

## Key sources

[OWASP Top 10:2025](https://owasp.org/Top10/2025/) · [WSTG 4.2](https://owasp.org/www-project-web-security-testing-guide/v42/) · [ASVS](https://owasp.org/www-project-application-security-verification-standard/) · [MITRE ATT&CK](https://attack.mitre.org) · [NIST 800-53 r5.2.0](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · [NIST 800-61r3](https://csrc.nist.gov/news/2025/nist-revises-sp-800-61) · [PTES](http://www.pentest-standard.org/) · [PortSwigger Web Security Academy](https://portswigger.net/web-security) · [OWASP Cheat Sheets](https://cheatsheetseries.owasp.org/) · [CIS Benchmarks](https://www.cisecurity.org/cis-benchmarks) · [CISA KEV](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) · [GTFOBins](https://gtfobins.github.io/) · [LOLBAS](https://lolbas-project.github.io/) · [OffSec](https://www.offsec.com/) · [TCM PNPT](https://certifications.tcm-sec.com/pnpt/)

## Honesty note

No systems were scanned, exploited, or attacked during research — documentation analysis only. The skill requires written authorization before any active testing, validation of findings before reporting, and never claiming "secure"/"compromised"/"clean" without evidence.
