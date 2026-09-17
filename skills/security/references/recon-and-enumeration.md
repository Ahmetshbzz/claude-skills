# Recon & Enumeration

## Contents
- Scope discipline first
- Passive recon / OSINT
- Active recon & scanning
- Service enumeration by protocol

## Scope discipline first

Recon still respects scope. “Passive” means the assessor does not intentionally probe the target, not that activity is undetectable or consequence-free: third-party services log queries, alerts can propagate, and privacy/program rules still apply. Confirm every active target and data source against scope and RoE.

## Passive recon / OSINT

Gather intelligence without touching target systems:
- **DNS / WHOIS** — registrant, NS/MX/A/CNAME; tools `whois`, `dig`, `dnsx`, `subfinder`.
- **Certificate Transparency** — `crt.sh`, Censys reveal subdomains via TLS SAN entries.
- **Internet scan databases** — Shodan, Censys, FOFA expose services/banners/TLS without contacting the target.
- **Search dorking** — `site:`, `filetype:`, `inurl:`, `intitle:` for exposed files, panels, configs.
- **Code & secrets** — GitHub/GitLab history; `trufflehog`, `gitleaks` for leaked credentials.
- **People/tech** — LinkedIn org charts, job posts (stack inference), email-format enumeration (`hunter.io`).
- **History** — Wayback Machine for removed endpoints/legacy content.
- **Email posture** — SPF/DKIM/DMARC analysis.

## Active recon & scanning

`nmap` is the standard. Tune timing/rate to the RoE (aggressive scans can disrupt fragile services).
```
nmap -sn 10.0.0.0/24                                  # host discovery
nmap -sS -sV -O -p- --min-rate 5000 <target>          # SYN scan, version + OS
nmap -sV --script=default,safe,vuln <target>          # NSE enumeration
nmap -sU --top-ports 100 <target>                     # UDP (DNS/SNMP/TFTP)
```
Then automated CVE correlation with Nessus / OpenVAS against discovered versions — treat scanner output as a starting point, not truth (manual testing finds what scanners miss; scanners also false-positive).

## Service enumeration by protocol

- **HTTP/S (80/443)** — `whatweb`/`wappalyzer` fingerprint; directory/content discovery `feroxbuster`/`gobuster`/`ffuf`; then web-app testing (see `web-app-testing.md`).
- **SMB (445)** — `enum4linux-ng`, `nxc`/`crackmapexec`, `smbclient`: shares, users, OS, null sessions.
- **LDAP (389/636)** — anonymous bind; enumerate AD users/groups/objects.
- **SNMP (161/UDP)** — community-string guessing; `snmpwalk` MIB traversal.
- **DNS (53)** — zone transfer attempt (`dig axfr`), subdomain brute (`massdns`).
- **FTP (21)** — anonymous login, banner.
- **DBs (1433/3306/5432)** — banner, version, default/weak creds (in scope only).
- **SSH (22)/RDP (3389)** — version, supported algorithms/NLA; never brute outside RoE.

Record everything (hosts, ports, versions, evidence) as you go — the enumeration log feeds both exploitation and the report.
