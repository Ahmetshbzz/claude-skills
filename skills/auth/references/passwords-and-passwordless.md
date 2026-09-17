# Passwords & Passwordless

## Contents
- Passkeys / WebAuthn
- Platform vs roaming
- Why passkeys
- TOTP & recovery codes
- Step-up auth
- Password hashing (Argon2id)
- NIST SP 800-63B-4 rules
- Breach checking

## Passkeys / WebAuthn (FIDO2)

WebAuthn L3 (W3C CR, 2026) + CTAP2. A passkey is a FIDO2 **discoverable credential** (synced via iCloud/Google or hardware-bound).

**Registration:** RP issues a challenge → `navigator.credentials.create({ publicKey: { challenge, rp:{id}, user, pubKeyCredParams:[{alg:-8},{alg:-7},{alg:-257}], authenticatorSelection:{residentKey:'required', userVerification:'required'}, attestation:'none' }})` → authenticator returns attestation + clientDataJSON → RP verifies type/`challenge`/`origin`/signature and stores `credential_id`, `public_key`, `sign_count`, `aaguid`.

**Authentication:** RP challenge → `navigator.credentials.get({ publicKey:{ challenge, rpId, userVerification:'required', allowCredentials:[] }})` (empty list = passkey/discoverable flow) → RP verifies type/`challenge`/`origin`, `rpIdHash`, UV flag, signature vs stored key, `sign_count` monotonic (0 = synced passkey, OK).

## Platform vs roaming

Platform (Touch ID/Face ID/Windows Hello — internal, syncable) vs roaming (YubiKey/security key — USB/NFC/BLE, single-device). Both are phishing-resistant via origin binding.

## Why passkeys

Phishing-resistant by construction (credential valid only on the real origin, not a look-alike), no shared secret to breach, SIM-swap-safe (no SMS). NIST 800-63B-4 expects an AAL2 phishing-resistant option and requires phishing-resistant authenticators at AAL3.

## TOTP & recovery codes

TOTP (RFC 6238): 6-digit, 30s window, HMAC-SHA1. Not phishing-resistant (real-time proxy phishing works) — a fallback factor, not the goal. Store the shared secret encrypted, allow ±1 step skew, rate-limit attempts. **Recovery codes:** 8–10 single-use codes at enrollment, stored as bcrypt hashes, regenerated after use or any factor change.

## Step-up auth

For high-risk actions (add payment method, change email, admin ops) require re-auth: API returns `401` / `WWW-Authenticate: … error="insufficient_user_authentication"` (or OIDC `acr_values="phr"` / `max_age=0`); user completes a second factor; new token carries an elevated `acr`; the API checks `acr` before allowing the operation.

## Password hashing (Argon2id)

OWASP-recommended (memory-hard). Minimum 19 MiB / t=2 / p=1; prefer 46–64+ MiB. Store the full encoded string (`$argon2id$v=19$m=…,t=…,p=…$salt$hash`). bcrypt (cost ≥ 12) only for legacy/FIPS — and bcrypt's 72-byte input limit means pre-hash long inputs with HMAC-SHA256 then base64. PBKDF2-HMAC-SHA256 ≥ 600k iterations for FIPS contexts.

## NIST SP 800-63B-4 rules (Final, 2025)

8-char minimum with MFA / 15 without; support ≥ 64 chars (passphrases) and full Unicode (NFC-normalize); **no composition rules**, **no periodic rotation** (force change only on compromise evidence); compare against a breach blocklist.

## Breach checking (HIBP k-anonymity)

`SHA1(password)` → send the first 5 hex chars to `api.pwnedpasswords.com/range/{prefix}` → check if the suffix appears in the response. Never send the full hash. Do it at registration and password change (not at login — timing oracle). Reject breached passwords.
