# Verification runbooks

Use the smallest runbook that proves the stated requirement, then add integration layers until every system boundary is covered. Record commands, versions, inputs, outputs, and assertions.

## File transcode gate

1. Probe input and save the required invariant fields.
2. Run FFmpeg with a captured argument array and sanitized logs.
3. Assert process termination and resource budgets.
4. Probe output and compare structural invariants.
5. Decode every required output stream.
6. Check frame/sample counts, duration, timestamps, A/V skew, color, loudness, captions, and metadata.
7. Run the chosen objective metric and inspect representative/worst regions.
8. Play on the target matrix.

Decode-through example:

```bash
ffmpeg -v error -xerror -i output.mp4 -map 0 -f null -
```

Do not treat a zero exit code as proof that warnings, concealed corruption, dropped streams, or semantic drift are acceptable.

## Deterministic smoke media

Use FFmpeg lavfi sources for plumbing tests, not for codec-quality conclusions. Query the installed source/filter names first.

Example video and audio generation:

```bash
ffmpeg -v error \
  -f lavfi -i testsrc2=size=1280x720:rate=30000/1001:duration=5 \
  -f lavfi -i sine=frequency=1000:sample_rate=48000:duration=5 \
  -c:v libx264 -pix_fmt yuv420p \
  -c:a aac -shortest \
  smoke-input.mp4
```

Verify the exact encoders exist before using this command. Create scratch media outside the repository and remove it after the test.

## Seek or poster gate

- Probe and validate a finite duration.
- Calculate the requested semantic timestamp in typed application code.
- Pass the timestamp as its own `-ss` argument.
- Define whether the selected frame must be at, before, or after the target time.
- Decode and inspect the image dimensions, color, and content.
- Test unknown duration, very short media, sparse keyframes, rotation, and malformed input.

Never pass `10%` to `-ss`.

## ABR and packaging gate

- Inspect keyframe timestamps and random-access type for every rendition.
- Check segment/fragment alignment and duration tolerance.
- Traverse every manifest URI and byte range.
- Decode each representation and language/accessibility track.
- Run current profile validators.
- Exercise startup, seeking, switching, discontinuity, live-edge, DVR, and end-of-event behavior.
- Test origin/CDN range, cache, CORS, stale, and failover behavior.
- For low latency, measure capture-to-render p50/p95/p99.

## Encryption and DRM gate

- Confirm the muxer or packager supports the required scheme and profile.
- Inject keys through an approved secret boundary with no process/log exposure.
- Inspect signaling, KID mapping, rotation, and segment boundaries.
- Decrypt through an authorized independent path.
- Obtain licenses from each required DRM system on target devices.
- Test entitlement denial, expiry, renewal, offline mode, revocation, clock skew, and rotation.

FFmpeg encryption-option success alone does not pass this gate.

## Live contribution gate

Measure and fault-inject:

- Packet loss, burst loss, jitter, reordering, duplication, RTT, and bandwidth reduction.
- Encoder, process, host, route, receiver, packager, origin, and CDN failure.
- Credential rotation and expiration.
- Reconnect storms and flapping.
- Timestamp continuity, A/V sync, captions, SCTE-35, and keyframes through recovery.
- Sustained latency and memory/resource trends.

Record whether recovery is seamless, discontinuous, or session-replacing. Do not call a failover hitless unless the measured output satisfies a defined loss/duplication/timestamp criterion.

## Hardware gate

- Capture device, driver, FFmpeg build, and component help.
- Prove the selected backend initialized; detect fallback.
- Inspect the complete frame-memory path.
- Compare quality and bitrate to the accepted reference.
- Run increasing concurrency and sustained soak.
- Test device loss/reset and scheduler drain.
- Verify CPU fallback admission or fail-closed behavior.

## Security gate

- Run malformed and adversarial media corpus in the production sandbox.
- Attempt prohibited local/network protocols and indirect references.
- Exceed each input/output/resource limit and verify bounded termination.
- Attempt path traversal, overwrite, symlink, and cross-tenant access.
- Verify no secret, signed URL, key, or raw customer metadata reaches logs.
- Confirm partial output is not published after failure or cancellation.
- Verify worker cleanup and queue fairness after pathological jobs.

## libav gate

- Run the matching release/ABI smoke test.
- Exercise send/receive drain and `EAGAIN` transitions.
- Inject I/O error and cancellation at open, read, decode, filter, encode, write, and trailer stages.
- Run leak, sanitizer, and concurrency tests appropriate to the language boundary.
- Compare timestamp and stream invariants to the CLI reference path when semantics should match.

## Evidence classification

Report each requirement as:

- Verified: the stated target and complete acceptance test passed.
- Partial: a narrower layer passed, such as build or structural probe, while integration remains.
- Failed: observed output contradicts the invariant.
- Unverified: required target, credential, device, player, or measurement was unavailable.

Never promote a partial result to verified. A mock, lavfi source, local file, or single player proves only that layer.
