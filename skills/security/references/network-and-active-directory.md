# Network & Active Directory Testing

## Contents
- Network scanning methodology
- Critical services
- Active Directory attack paths
- Linux privilege escalation
- Windows privilege escalation
- LOLBAS / GTFOBins

All techniques here are for authorized, in-scope internal testing. Map to MITRE ATT&CK IDs in findings.

## Network scanning methodology

1. Host discovery (`nmap -sn`). 2. Full TCP port scan (`-p-`). 3. Service/version (`-sV`). 4. OS fingerprint (`-O`). 5. NSE (`default,safe,vuln`). 6. CVE correlation (Nessus/OpenVAS). Tune rate to RoE; some services are fragile.

## Critical services

- **445 SMB** — MS17-010-class, relay, share/user enumeration.
- **389/636 LDAP** — AD enumeration.
- **1433/3306/5432** — DB access, weak creds.
- **3389 RDP** — BlueKeep-class, NLA check, spraying (in RoE).
- **22 SSH** — version/algorithm review, key exposure.

## Active Directory attack paths

The most common internal target. All documented in ATT&CK:
- **LLMNR/NBT-NS poisoning** (T1557.001) — `Responder` captures NetNTLM hashes on misconfigured LANs.
- **Password spraying** (T1110.003) — 1–2 attempts/account to avoid lockout.
- **Kerberoasting** (T1558.003) — request TGS for SPNs; crack the service account's hash offline (`hashcat`). Detect Event 4769 with RC4 (etype 0x17). Mitigate: AES, gMSA, 25+ char passwords.
- **AS-REP roasting** (T1558.004) — accounts without Kerberos pre-auth yield crackable AS-REPs unauthenticated.
- **Pass-the-Hash / Pass-the-Ticket** (T1550.002/003) — reuse NTLM hash / Kerberos ticket for lateral movement.
- **DCSync** (T1003.006) — replicate credentials with replication rights (`mimikatz lsadump::dcsync`).
- **Golden/Silver tickets** (T1558.001) — forge TGTs/TGS after KRBTGT/service-account compromise.
- **BloodHound / SharpHound** (S0521) — graph AD (ACLs, sessions, admin rights); "shortest path to Domain Admin." Blue teams run it to **cut** paths before attackers find them.

## Linux privilege escalation

Enumerate first (`linpeas`, manual). Common categories:
- **SUID/SGID** — `find / -perm -4000 -type f 2>/dev/null`; abuse via **GTFOBins**.
- **sudo** — `sudo -l`; `NOPASSWD`, overly broad rules, version exploits.
- **cron** — world-writable scripts run by root.
- **Writable `/etc/passwd`**, **NFS `no_root_squash`**, **capabilities** (`getcap -r /`), **kernel** (Dirty COW/Pipe — match version to CVE).

## Windows privilege escalation

Enumerate (`winPEAS`). Categories:
- **Unquoted service paths**, **weak service permissions** (modify binary/config) → redirect to payload.
- **AlwaysInstallElevated** (both registry keys set → MSI as SYSTEM).
- **Stored creds** — `cmdkey /list`, Credential Manager, AutoLogon registry, SAM.
- **Token impersonation** — `SeImpersonatePrivilege` → Potato family (PrintSpoofer, GodPotato).
- **UAC bypass** — version-specific (see LOLBAS).

## LOLBAS / GTFOBins

- **GTFOBins** (gtfobins.github.io) — Unix binaries abusable for shell/privesc/file-read once you have some access (e.g. SUID `find`, `vim`).
- **LOLBAS** (lolbas-project.github.io) — Windows-native binaries (`certutil`, `mshta`, `regsvr32`, `wmic`) abusable for execution/persistence — "living off the land," bypassing app allowlisting without external tools.

Defensively, both lists are detection goldmines: alert on anomalous use of these binaries.
