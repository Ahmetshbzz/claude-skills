# Certifications Map

## Contents
- Offensive / practical
- Defensive / management
- Learning path

The certs the user referenced ("international certifications, white-hat and black-hat") map to the professional offensive + defensive tracks below. All teach techniques for **authorized** testing and defense.

## Offensive / practical

| Cert | Issuer | Level | Format | Covers |
|---|---|---|---|---|
| **OSCP / OSCP+** | OffSec | intermediate | 24h practical, 4 machines + report | external/internal pentest, Linux/Windows privesc, web basics, AD, reporting (PEN-200). OSCP+ expires 3y |
| **OSEP** | OffSec | advanced | 48h practical | evasion, AV/EDR bypass, advanced AD, custom shellcode (PEN-300; OSCE3 trilogy) |
| **OSWE** | OffSec | advanced | 48h practical | white-box web exploitation from source (WEB-300; OSCE3) |
| **PNPT** | TCM Security | intermediate | 5-day practical + report + live debrief | realistic network pentest, OSINT, AD compromise, professional report; no MCQ |
| **GPEN** | GIAC/SANS | intermediate | proctored | pentest methodology, recon, exploitation, password attacks (SEC560) |
| **GWAPT** | GIAC/SANS | intermediate | proctored | web app pentest, OWASP methodology (SEC542) |
| **CRTP** | Altered Security | intermediate | practical lab | AD attack paths, Kerberoasting, BloodHound, lateral movement |
| **CRTO** | Zero-Point Security | intermediate | practical lab | red-team ops, Cobalt Strike, C2 tradecraft, OPSEC |
| **CEH** | EC-Council | foundation–intermediate | MCQ | broad ethical-hacking concepts, tools; less practical than OSCP |

## Defensive / management

| Cert | Issuer | Level | Covers |
|---|---|---|---|
| **CompTIA Security+** | CompTIA | foundation | security fundamentals, threats, IAM, entry SOC/IT; DoD 8570 |
| **CISSP** | ISC2 | senior | 8 domains (risk, asset, architecture, network, IAM, assessment/testing, operations, software security); management/architect |
| **GSEC** | GIAC/SANS | foundation | security essentials, hardening, practical defense |
| **GCIA** | GIAC/SANS | intermediate | intrusion analysis, network forensics, SOC |
| **GCIH** | GIAC/SANS | intermediate | incident handling, IR lifecycle, malware triage |

## Learning path

```
Entry            → Security+
Offensive        → CEH (theory) → PNPT (practical) → OSCP → OSEP / OSWE
Active Directory → CRTP → CRTO
Web focus        → GWAPT → OSWE
SOC / detection  → GSEC → GCIA → GCIH
Management / GRC → Security+ → CISSP
```

Practical, hands-on certs (OSCP, PNPT, CRTO) demonstrate real capability; CISSP signals breadth + management. For this skill's "both protect and (authorized) penetrate" goal, the strong combination is an **offensive practical track (OSCP → OSEP/CRTO)** paired with a **defensive/architecture credential (CISSP)** and **IR depth (GCIH)**. All assume the Rule 0 authorization discipline in `engagement-and-ethics.md`.
