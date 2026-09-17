# Defensive Security & Blue Team

## Contents
- Secure SDLC
- Threat modeling (STRIDE)
- Hardening & defense-in-depth
- Zero trust
- Detection engineering
- Threat hunting

## Secure SDLC

Build security into every phase, not a test at the end:

| Phase | Activities |
|---|---|
| Requirements | security requirements from ASVS L1/L2/L3; abuse cases |
| Design | STRIDE threat modeling; architecture review; control selection |
| Development | secure coding standards; SAST/IDE plugins; code review |
| Testing | SAST, DAST, IAST, SCA (dependency/SBOM scanning) |
| Deployment | IaC scanning; container image scanning; secret detection |
| Maintenance | continuous vuln monitoring; patching; periodic pentest |

## Threat modeling (STRIDE)

Apply STRIDE per component and data flow during design:

| Threat | Property violated | Example |
|---|---|---|
| **S**poofing | Authentication | stolen session token |
| **T**ampering | Integrity | record modified via SQLi |
| **R**epudiation | Non-repudiation | log manipulation |
| **I**nfo disclosure | Confidentiality | PII via IDOR |
| **D**enial of service | Availability | lockout flood |
| **E**levation of privilege | Authorization | JWT role tampering |

Process: scope (data-flow diagram, trust boundaries) → identify assets/boundaries → STRIDE each component/flow → enumerate threats (score CVSS/DREAD) → mitigations with owners → validate and keep the model current. **Attack trees** complement STRIDE for quantified, goal-oriented analysis (root = adversary goal). Tools: OWASP Threat Dragon, MS Threat Modeling Tool.

## Hardening & defense-in-depth

- **Least privilege** — minimal permissions; no standing admin; just-in-time access.
- **Attack-surface reduction** — disable unused services/ports, remove software, app allowlisting (AppLocker/WDAC).
- **Secure baselines** — **CIS Benchmarks** (L1 hygiene, L2 defense-in-depth) per OS/cloud/container/app.
- **Patch management** — **CISA KEV** first (confirmed exploited), then CVSS + asset criticality.
- **Segmentation** — microsegment to contain lateral movement; default-deny firewalls; separate admin networks.
- **Encryption** — TLS 1.2+ in transit, AES-256 at rest, no plaintext secrets.

## Zero trust

"Never trust, always verify": authenticate/authorize every request, least-privilege resource-specific access, assume breach (segment + monitor). Supplements (doesn't replace) perimeter defense; identity-centric. Reference: NIST SP 800-207.

## Detection engineering

Apply engineering discipline to detection logic:
- **SIEM** (Splunk, Sentinel, Elastic, Chronicle) — centralize logs, correlate (e.g. failed-logins-then-success).
- **Sigma** — vendor-neutral YAML detection rules with ATT&CK technique tags; compile to SPL/KQL/Kusto; SigmaHQ has thousands of community rules.
- **ATT&CK-aligned** — use Detection Strategies/Analytics/Data Components to map technique → log source → behavioral detection, giving a coverage model.
- **EDR** (CrowdStrike, Defender for Endpoint, SentinelOne, Cortex XDR) — endpoint telemetry + behavioral/ML detection + response (kill/isolate/quarantine). ATT&CK Evaluations give objective coverage data.

Write detections for the offensive techniques in the other references: RC4 Kerberoasting (4769), LLMNR poisoning, LOLBAS/GTFOBins anomalies, spray patterns (4625), suspicious child processes, C2 beacon timing.

## Threat hunting

Proactive, hypothesis-driven (assume detections were bypassed). MITRE's method: hypothesis from intel/ATT&CK TTP → identify required data sources → develop analytics → search → investigate → improve detection coverage from gaps found. Run on a cadence; feed findings back into detection engineering.
