# Errors, validation, and configuration

Errors are contracts across layers. Preserve cause and operational context internally while exposing stable, bounded, non-sensitive behavior to callers.

## Library versus application errors

For a reusable library:

- Define a typed error surface with stable variants callers can act on.
- Use `thiserror` or manual implementations to preserve sources without coupling callers to an application error container.
- Avoid variants that expose internal dependency types unless deliberately public.
- Mark non-exhaustiveness only after considering downstream matching.
- Document retryability, partial effects, and invalidation of state.

At an application boundary, an error context type such as `anyhow` can collect causes for logs and control flow that does not need public matching. Do not return it as the stable library API.

Expected domain outcomes may be enums rather than errors. Do not use panic for validation, I/O, user input, missing config, or ordinary state conflicts.

## Context and redaction

Add context at the layer that knows the operation:

```text
database driver error
→ repository operation and record class
→ application command and correlation identity
→ sanitized HTTP/CLI response
```

Keep secrets, tokens, passwords, raw connection strings, signed URLs, PII, and unbounded input out of `Display`, logs, traces, and user responses. Separate safe fields from diagnostic causes.

## Boundary validation

Deserialize only into an external input type, then validate and convert into domain types.

Validate:

- Body and decompressed size before full allocation.
- String length, normalization, character policy, and identifiers.
- Numeric range, units, overflow, and cross-field invariants.
- Collection count and nesting depth.
- Enum/version compatibility and unknown-field policy.
- URLs, hosts, redirects, and resolved addresses for outbound fetches.
- File/archive paths and expansion budgets.

`serde(deny_unknown_fields)` can catch schema drift for closed request objects but harms forward compatibility for extensible formats. Choose per contract and versioning strategy.

Runtime shape validation does not perform authorization, business validation, resource limiting, or malware detection.

## Configuration

Load configuration once at startup through a typed schema:

- Separate required values, optional values, and defaults.
- Validate ranges, relationships, URLs, key material metadata, and environment-specific policy.
- Fail closed before serving when a required security or durability control is invalid.
- Inject validated configuration into components; do not scatter environment reads.
- Record non-secret effective configuration and a version/hash for operations.

Do not silently fall back from TLS to plaintext, durable to in-memory, authenticated to anonymous, or hardware to software when the property is required.

## Secrets

- Retrieve secrets from an approved secret provider or protected process environment at the composition root.
- Use types that avoid accidental `Debug`/`Display` exposure.
- Minimize copies and lifetime; zeroization helps only where compiler/runtime behavior and threat model make it meaningful.
- Support rotation without process-wide inconsistent state.
- Never put secrets in CLI arguments, source, fixtures, crash reports, or metrics.
- Test provider outage, expiry, revoked credentials, and partial rotation.

## Panic policy

Panic indicates a violated programming invariant or unrecoverable process state, not ordinary control flow.

- Public libraries document every panic surface and prefer fallible APIs for caller-controlled input.
- Service task panics must be observed; a dropped `JoinHandle` can hide them.
- `catch_unwind` is not general recovery and does not make corrupted invariants safe.
- No unwind may cross a C ABI boundary unless the exact ABI and behavior explicitly support it; catch or abort at the boundary.

## HTTP errors

Map errors centrally to an explicit problem schema:

- Stable machine code/type.
- Correct HTTP status.
- Safe title/detail.
- Correlation identity.
- Field violations where appropriate.

Do not expose database, filesystem, stack, or dependency messages. Log the internal source chain once with structured context.

## CLI errors

- Send user-facing errors to stderr and successful output to stdout.
- Use documented exit-code classes.
- Keep machine-readable mode stable and free of logs.
- Include actionable context without secrets.
- Distinguish invalid usage, rejected input, dependency failure, and partial side effects.

## Tests

- Every error variant and mapping.
- Source-chain preservation.
- Secret and PII redaction.
- Invalid config fail-closed behavior.
- Boundary size/depth/range limits.
- Unknown-field and version-compatibility policy.
- Panic observation for supervised tasks.
