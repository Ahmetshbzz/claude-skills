# Methodologies & Frameworks

## Contents
- PTES
- Cyber Kill Chain
- MITRE ATT&CK (v19.2)
- OWASP WSTG
- OWASP Top 10:2025
- OWASP ASVS
- OSSTMM

## PTES (Penetration Testing Execution Standard)

Seven phases — the spine of a professional engagement:
1. **Pre-engagement** — scoping, authorization, RoE, legal, emergency contacts.
2. **Intelligence gathering** — passive/active recon, OSINT, attack-surface mapping.
3. **Threat modeling** — high-value assets, likely vectors, prioritize by business risk.
4. **Vulnerability analysis** — identify and correlate from scans, manual testing, research.
5. **Exploitation** — establish access, in scope only.
6. **Post-exploitation** — assess impact, lateral movement, privesc — without damage.
7. **Reporting** — findings, evidence, risk ratings, remediation.

## Cyber Kill Chain (Lockheed Martin)

Recon → Weaponization → Delivery → Exploitation → Installation → C2 → Actions on Objectives. Defenders aim to break the chain at any link. Strategic/campaign-level; pair with ATT&CK for technique granularity (weak for insider/non-linear attacks).

## MITRE ATT&CK (v19.2 review baseline)

ATT&CK is a catalog of observed adversary behavior. Verify the current version and object before use; v19.2 is the 2026-08-27 review baseline.

Reconnaissance · Resource Development · Initial Access · Execution · Persistence · Privilege Escalation · **Stealth** · **Defense Impairment** · Credential Access · Discovery · Lateral Movement · Collection · Command and Control · Exfiltration · Impact.

Domains include Enterprise, ICS, and Mobile. Map an ATT&CK ID only when evidence shows the technique behavior or the engagement explicitly emulated it. Do not force-map configuration flaws or CVEs merely because an attacker could exploit them. For detections, include required telemetry, analytic logic, assumptions, evasion limits, and validation. Source: [ATT&CK version history](https://attack.mitre.org/resources/versions/).

## OWASP WSTG (v4.2)

Web Security Testing Guide — 12 categories, test IDs `WSTG-<CAT>-<NN>`: Information Gathering (INFO), Configuration/Deployment (CONF), Identity (IDNT), Authentication (ATHN), Authorization (ATHZ), Session (SESS), Input Validation (INPV), Error Handling (ERRH), Cryptography (CRYP), Business Logic (BUSL), Client-side (CLNT), API (APIT). The most complete web methodology; pairs with ASVS as a checklist.

## OWASP Top 10:2025

| Rank | Category | Change vs 2021 |
|---|---|---|
| A01 | Broken Access Control | #1 retained; **SSRF merged in** |
| A02 | Security Misconfiguration | up from #5 |
| A03 | **Software Supply Chain Failures** | NEW (expands Vulnerable Components) |
| A04 | Cryptographic Failures | down from #2 |
| A05 | Injection | down from #3 |
| A06 | Insecure Design | retained |
| A07 | Authentication Failures | renamed |
| A08 | Software or Data Integrity Failures | retained |
| A09 | Security Logging & Alerting Failures | renamed |
| A10 | **Mishandling of Exceptional Conditions** | NEW (error handling, fail-open) |

Source: [owasp.org/Top10/2025](https://owasp.org/Top10/2025/). The 2025 edition is current — don't cite 2021 rankings as current.

## OWASP ASVS

Application Security Verification Standard — tiered requirements that double as a build checklist and a test plan. **L1** opportunistic (all apps), **L2** standard (most apps; manual + automated), **L3** advanced (high-value: banking/health/critical). Maps to WSTG. 5.0.0 is stable; 4.0.3 is the previous/legacy line.

## OSSTMM 3

Channel-based methodology (Human, Physical, Wireless, Telecom, Data Networks) measuring **operational** security with a quantified RAV score. Less common in commercial web work than OWASP/MITRE, but rigorous for scope/coverage metrics.
