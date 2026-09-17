# Security and hostile input

Treat media parsers, codecs, filters, protocols, subtitles, attachments, and metadata as an attack surface. Successful probing does not make an input safe.

## Threat model

For each service identify:

- Who controls bytes, URLs, options, metadata, filenames, and output destinations.
- Tenant and trust boundaries.
- Accessible filesystem, devices, network, cloud metadata, credentials, and control-plane APIs.
- CPU, memory, disk, file descriptor, process, GPU, and wall-time budgets.
- Confidentiality requirements for source, output, keys, logs, and thumbnails.
- Patch, rollback, incident, and evidence-retention procedures.

## Process invocation

- Invoke FFmpeg directly with an argument array; never via an interpolated shell command.
- Map product options to an allowlist of complete FFmpeg arguments.
- Keep input URLs and output paths as separate arguments after validation.
- Reject user-supplied filtergraphs, protocol options, device names, arbitrary maps, and output formats unless the product explicitly supports a constrained grammar.
- Redact secrets and signed URLs from telemetry and process diagnostics.
- Use a unique job directory outside the repository with canonicalized paths and exclusive ownership.

Do not rely on quoting alone. FFmpeg has its own option, URL, protocol, filter, and concat parsing surfaces after the shell boundary.

## Protocol and network controls

For untrusted file jobs:

- Disable network egress at the sandbox/container/host layer.
- Restrict FFmpeg protocols with an allowlist compatible with the job.
- Reject nested or indirect network references such as playlists, concat lists, or format-specific external resources unless explicitly required.
- Block link-local, loopback, private, metadata-service, multicast, and control-plane destinations for authorized fetch workers as appropriate.
- Revalidate every redirect and resolved address; enforce scheme, host, port, redirect, DNS, and byte budgets.

FFmpeg protocol options are defense in depth, not a substitute for network policy.

## Resource budgets

Validate before admission and enforce during execution:

- Maximum input bytes and fetched bytes.
- Maximum declared and decoded duration.
- Maximum streams, programs, chapters, attachments, and metadata size.
- Maximum dimensions, pixel rate, frame rate, sample rate, and channels.
- Maximum output bytes and expansion ratio.
- CPU time, wall time, resident memory, file descriptors, processes/threads, disk, and GPU memory/time.
- Maximum probe and analysis depth.

Metadata is untrusted and may lie. Runtime enforcement must terminate work that exceeds the budget. Termination must include the complete process group and cleanup of partial artifacts.

## Isolation

Use a dedicated unprivileged worker identity with:

- Read-only runtime and no package manager or compiler.
- Minimal filesystem mounts and a bounded writable job volume.
- No host socket, cloud credential, SSH key, or control-plane token.
- No device access unless required; hardware workers expose only required device nodes.
- Syscall, capability, namespace, and MAC controls appropriate to the platform.
- Network disabled or narrowly policy-controlled.
- Per-tenant/job isolation proportional to risk.

Containers are not automatically a sufficient security boundary. Decide whether VM or stronger sandbox isolation is required from tenant trust and exploit impact.

## Patch and vulnerability response

- Track the exact FFmpeg and dependency inventory.
- Monitor FFmpeg security advisories and distribution/vendor notices.
- Evaluate reachability against enabled components and accepted inputs.
- Rebuild, run golden regression/security media, canary, and roll forward.
- Preserve crashing samples securely with access control; do not publish customer data.
- Fuzz custom parsers, wrappers, and exposed codec/container paths where justified.

The absence of a public CVE is not evidence that arbitrary input is safe.

## Output handling

- Write to a job-private temporary path and publish atomically only after validation.
- Generate server-side output names; do not trust an input filename or extension.
- Verify output type from structure and decode, not extension.
- Apply correct content type, content disposition, cache, and download headers.
- Scan or constrain attachments and metadata copied into outputs.
- Do not expose partial, failed, or cross-tenant artifacts.
- Expire source and scratch data according to retention policy.

## Failure behavior

- Fail closed on invalid config, missing sandbox controls, unsupported component, resource enforcement failure, or output invariant failure.
- Classify customer-input errors separately from infrastructure and security errors.
- Return bounded, non-sensitive diagnostics.
- Preserve internal correlation, exact build, sanitized arguments, resource outcome, and failure stage.
- Rate-limit repeated pathological jobs and protect shared queues from starvation.

## Security acceptance

Test at least:

- Malformed/truncated containers and codec payloads.
- Extreme metadata, stream count, dimensions, duration, time bases, and nesting.
- Network and local-file protocol attempts.
- Path traversal, overwrite, symlink, and cross-tenant access attempts.
- Cancellation, timeout, out-of-memory, disk-full, and worker crash cleanup.
- Secret redaction and signed-URL handling.
- Output publication only after independent validation.
