# Operations and capacity

Operate media work as a bounded state machine. FFmpeg is one processing component; correctness also depends on admission, storage, retries, publication, observability, and recovery.

## Job state and idempotency

Use durable states such as:

```text
accepted → probing → admitted → processing → validating → publishing → complete
                                      ↘ failed or cancelled
```

Define legal transitions and persist the attempt identity, input version, pipeline version, target profile, and output namespace.

- Deduplicate submission with a stable idempotency key and a database uniqueness constraint.
- Fence concurrent attempts so an old worker cannot publish after a newer attempt wins.
- Write outputs to attempt-scoped paths.
- Publish atomically only after validation.
- Make repeated completion safe and make cleanup independent of business completion.
- Do not use “check then insert” as the idempotency boundary.

For live publication, use session identity and fencing at the point that owns the public stream.

## Admission and backpressure

Admission must account for the complete resource shape:

- Decode and encode implementation/device.
- Resolution, frame rate, codec, bit depth, and content complexity.
- Filter graph and device transfers.
- Input/output bandwidth and storage.
- Expected duration and deadline.
- Tenant quota and priority.

Use bounded queues. Reject, defer, or degrade explicitly when the system cannot meet the SLO. An unbounded queue turns overload into stale work, storage growth, and cascading failure.

Keep concurrency limits at the scarce resource: CPU cores, GPU engines/memory, disk throughput, network, origin, or external license service. A global worker count alone is insufficient for heterogeneous jobs.

## Cancellation and deadlines

- Propagate user cancellation and service shutdown to the FFmpeg process or libav loop.
- Send a bounded graceful termination only when it preserves required output semantics; otherwise terminate and discard the partial artifact.
- Kill the complete process group after the grace deadline.
- Stop upstream reads and downstream writes.
- Release device sessions, temporary storage, locks, and leases deterministically.
- Record cancellation separately from input failure and infrastructure failure.

Do not mark a cancelled or timed-out artifact complete because FFmpeg emitted a playable prefix.

## Retry policy

Retry only classified transient failures and only when the side effect is idempotent or fenced.

- Media parse/decode/validation failures are usually deterministic for the same bytes and pipeline.
- Network and managed-service failures may be transient, but need a retry budget and backoff.
- GPU initialization/device-loss failures need device health handling, not unlimited job retry.
- Disk full, memory pressure, or capacity rejection need remediation or rescheduling.
- Credential and authorization failures are not fixed by blind retry.

Persist sanitized failure category, stage, component, attempt, and exact build. Avoid putting raw stderr into a high-cardinality metric or user response.

## Observability

### Structured events

Emit bounded fields for:

- Job, attempt, tenant, pipeline version, worker, and device identifiers.
- Source media class without sensitive filenames or URLs.
- Selected codecs, profiles, dimensions, frame rate, and processing path.
- State transitions and stage durations.
- Exit/error category, cancellation reason, retry decision, and validation result.
- Input/output bytes and media duration.

### Metrics

Measure:

- Admission rejects, queue depth/age, active jobs, completions, failures, cancellations, retries.
- Probe, process, validation, and publish latency distributions.
- Real-time factor and throughput by bounded profile labels.
- CPU, memory, disk, network, GPU engines/memory, temperature or throttling when available.
- Decode errors, timestamp violations, dropped/duplicated frames, A/V skew, loudness/color failures.
- Live input/output bitrate, packet loss, retransmit, RTT, buffer, reconnect, and end-to-end latency.

Do not label metrics with customer filenames, URLs, arbitrary codec strings, commands, or full error text.

### Traces

Trace control-plane and I/O stages around the media process. Inject correlation through job metadata, not into the media bitstream unless the product defines an authorized timed marker.

## Capacity benchmark

Use production-equivalent hosts and representative media. For each workload point:

1. Warm the runtime and device.
2. Increase concurrency gradually.
3. Sustain long enough to expose thermal, memory, queue, and driver behavior.
4. Measure quality and artifact invariants, not throughput alone.
5. Inject cancellation and representative failures.
6. Repeat across hosts and report variance.

Capacity is the lowest stable concurrency that satisfies quality, latency, error, memory, and recovery gates with operational headroom. Vendor session counts and burst tests are not capacity evidence.

## Cost model

Include:

- Compute and accelerator allocation.
- Storage reads/writes, temporary space, and retained renditions.
- Network ingress/egress and CDN request amplification.
- Managed packager, DRM, metric, and egress charges.
- Idle/reserved capacity and failover headroom.
- Reprocessing from deployment, corruption, or policy changes.
- Operational labor and incident risk.

Report assumptions and sensitivity. Do not publish “GPU saves X%” or “codec Y is Z% cheaper” without the workload and pricing snapshot.

## Deployment and rollback

- Canary new builds and profiles using rights-safe golden media and limited production traffic.
- Version pipeline configuration with the artifact.
- Keep old workers able to drain; do not mix incompatible output semantics silently.
- Compare quality, bytes, errors, timing, and resource use against the previous version.
- Roll back code and configuration together.
- Revalidate existing partial jobs before resuming after a crash.
