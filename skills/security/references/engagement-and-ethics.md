# Engagement & Ethics (read first)

## Contents
- Authorization as a legal threshold
- Required documentation
- Legal landscape
- Engagement types
- Responsible disclosure
- Where to practice legally

## Authorization as a legal threshold

Written authorization is the single principle that separates professional security testing from a crime. Without it, every active technique is unlawful access. Authorization must come from the party with legal authority to grant it (the organization's legal representative), not merely a sysadmin. Confirm it before any active step, every engagement.

## Required documentation

- **Statement of Work / contract** — deliverables, timeline, terms.
- **Scope document** — explicit in-scope IP ranges, domains, apps, cloud accounts. Anything not listed is out of scope. Out-of-scope findings are not tested, even if visible.
- **Rules of Engagement (RoE)** — permitted techniques, testing windows, whether social engineering/DoS/phishing are allowed, and what to do if a production system destabilizes.
- **Get-out-of-jail letter** — signed, on letterhead, naming the authorized testers and window; carried during the engagement to present to law enforcement/ISPs.
- **Emergency contacts** — a client-side contact reachable 24/7 to confirm authorization and react to production impact.

## Legal landscape (non-exhaustive; not legal advice)

- **US — CFAA (18 U.S.C. §1030):** unauthorized access is a federal crime. *Van Buren* (2021) narrowed "exceeds authorized access" but authorization remains the line.
- **UK — Computer Misuse Act 1990:** §1 unauthorized access, §3 unauthorized modification. No statutory "ethical hacking" defense — authorization is the only protection.
- **EU — NIS2 (2022/2555):** incident-reporting and security-testing obligations for essential/important entities.
- **Extraterritoriality:** routing through foreign infrastructure does not remove home-jurisdiction liability.

## Engagement types

| Type | Authorization model | Objective |
|---|---|---|
| Black-box pentest | contract; no internal info | uninformed external attacker |
| Grey-box pentest | contract; partial info | realism + efficiency |
| White-box pentest | contract; full access/source | maximum coverage |
| Red team | contract; crown-jewel objectives; blue team uninformed | test detection & response |
| Purple team | contract; teams collaborate live | improve detection vs known TTPs |
| Bug bounty | program safe-harbor + public scope | crowdsourced discovery |
| Vulnerability assessment | written authorization | scan/identify, no exploitation |

Pentest maximizes findings in a time box; red team pursues objectives stealthily to test detection/response. Know which you're doing — it changes scope, noise tolerance, and reporting.

## Responsible disclosure

For researchers: ensure authorization; report through the owner's declared channel (`security.txt` per RFC 9116, program page, or security contact); provide bounded reproduction detail; follow the program's coordinated-disclosure timeline and applicable law; never demand payment or access data beyond the minimum proof. For organizations: define acknowledgement, triage, remediation, and disclosure service levels appropriate to severity; credit good-faith researchers when agreed and protect in-scope research through clear safe-harbor terms.

## Where to practice legally

Systems you own; deliberately vulnerable labs (PortSwigger Web Security Academy, Hack The Box, TryHackMe, DVWA, VulnHub, OWASP Juice Shop); CTFs; or a bug-bounty program's published scope. Never "just test" a live third-party system you don't have written permission for.
