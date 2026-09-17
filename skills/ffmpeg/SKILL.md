---
name: ffmpeg
description: Use when working on FFmpeg/libav transcoding, streaming, media analysis, codecs, HDR, or hardware acceleration.
---

# FFmpeg and Media Systems

Build media pipelines from measured target capabilities and explicit media invariants. Do not treat a remembered command, codec name, container extension, or vendor claim as proof that a pipeline is correct.

## Start with evidence

Before changing a command or architecture:

1. Inspect the real input with `ffprobe`; preserve the machine-readable output used for the decision.
2. Record the exact FFmpeg version, build configuration, enabled components, platform, driver, and accelerator.
3. Query the specific encoder, decoder, filter, protocol, muxer, or demuxer help required by the task.
4. Define output invariants: streams, timestamps, duration, frame rate, color, audio, captions, metadata, packaging, latency, and compatibility.
5. Create a minimal representative sample that reproduces the problem without exposing customer media.
6. Run the smallest end-to-end test that can falsify the proposed solution.

Use [toolchain, build, and licensing](references/toolchain-build-and-licensing.md) for discovery commands and distribution boundaries. The maintained-source baseline is in [sources and confidence](references/sources-and-confidence.md); re-check version-sensitive facts at use time.

## Execution workflow

### 1. Classify the pipeline

Identify all applicable axes:

- File, VOD, live, realtime, contribution, packaging, playback, or analysis.
- CPU, hardware decode, hardware filters, hardware encode, or mixed transfer path.
- Trusted mezzanine, partner feed, browser upload, or hostile multi-tenant input.
- Quality target, bitrate ceiling, latency budget, throughput target, and failure budget.
- SDR, HDR10, HLG, Dolby Vision, wide gamut, alpha, interlaced, variable frame rate, captions, or timed metadata.
- Single file, ABR presentation, encrypted package, or complete DRM ecosystem.

### 2. Model timestamps and media state

Make these explicit before filtergraph design:

- Input and output time bases, start time, duration, discontinuities, wrap, edit lists, and sync authority.
- Decode order versus presentation order.
- Frame-rate policy: preserve VFR, convert to CFR, or reject ambiguity.
- Pixel format, bit depth, chroma subsampling, range, primaries, transfer, matrix, and mastering metadata.
- Sample format, sample rate, channel layout, loudness target, and synchronization policy.

Use [media analysis and invariants](references/media-analysis-and-invariants.md) and [color, HDR, and filters](references/color-hdr-and-filters.md).

### 3. Choose and prove the processing path

- Select codec and rate control from playback support, quality, latency, royalty, power, and cost constraints.
- Select hardware only after capability discovery and representative benchmark.
- Keep frames on one hardware device only when the entire filter path supports the required format and semantics.
- Treat every hardware upload, download, pixel-format conversion, scale, and synchronization point as measurable work.
- Bound queues and propagate cancellation through every I/O and worker boundary.

Use [encoding and quality](references/encoding-and-quality.md), [hardware acceleration](references/hardware-acceleration.md), and [operations and capacity](references/operations-and-capacity.md).

### 4. Package or transport deliberately

- Align encoder random-access structure with segment, fragment, part, and manifest rules.
- Separate transport resilience, encoder recovery, packager failover, origin failover, and player recovery.
- Separate encryption primitives from entitlement, key rotation, license issuance, playback policy, and device security.
- Define latency from capture timestamp to rendered frame, not from a single component setting.

Use [packaging and streaming](references/packaging-and-streaming.md) and [live contribution and realtime](references/live-contribution-and-realtime.md).

### 5. Verify the artifact and the system

Compilation and exit status are insufficient. Run the applicable gates from [verification runbooks](references/verification-runbooks.md):

- Structural `ffprobe` assertions.
- Decode-through and frame/sample accounting.
- Timestamp, sync, color, loudness, caption, and metadata checks.
- Objective metric plus visual or listening review on representative content.
- Manifest, segment, encryption, origin, CDN, and target-player checks.
- Soak, cancellation, retry, backpressure, failover, resource, and security tests.

## Non-negotiable rules

- Never interpolate untrusted values into a shell command. Use an argument array and validated allowlisted options.
- Never allow arbitrary FFmpeg protocols, network egress, filter scripts, device access, or output paths for hostile input.
- Never claim codec, muxer, filter, protocol, or hardware support without querying the actual target build.
- Never infer color correctness from codec, container, resolution, or bit depth alone.
- Never copy timestamps blindly. State the sync policy and prove monotonic output at every required boundary.
- Never publish universal preset, CRF, quality, density, latency, or cost numbers. Benchmark the target workload.
- Never call encryption a complete DRM solution.
- Never call SRT bonding, RTP path merging, encoder redundancy, and origin failover equivalent.
- Never hide decode errors, corrupt frames, dropped captions, or timestamp repair behind a successful process exit.
- Never place secrets, encryption keys, signed URLs, or customer media identifiers in commands, logs, or reports.
- Never use FFmpeg or libav in a long-running service without deadlines, cancellation, bounded memory, and deterministic cleanup.

## Decision references

| Task | Read |
|---|---|
| Version, build, components, licensing, distribution | [Toolchain, build, and licensing](references/toolchain-build-and-licensing.md) |
| Probe, streams, timestamps, duration, frame counts, invariants | [Media analysis and invariants](references/media-analysis-and-invariants.md) |
| Codec, rate control, GOP, bitrate ladder, VMAF, quality review | [Encoding and quality](references/encoding-and-quality.md) |
| Pixel formats, scaling, filtergraphs, SDR/HDR, tone mapping | [Color, HDR, and filters](references/color-hdr-and-filters.md) |
| NVENC, QSV, VAAPI, VideoToolbox, AMF, Vulkan | [Hardware acceleration](references/hardware-acceleration.md) |
| Loudness, channel layouts, captions, subtitles, SCTE-35 | [Audio, captions, and timed metadata](references/audio-captions-and-timed-metadata.md) |
| HLS, LL-HLS, DASH, LL-DASH, CMAF, encryption and DRM boundary | [Packaging and streaming](references/packaging-and-streaming.md) |
| RTMP, SRT, RIST, WHIP, WHEP, WebRTC, latency and redundancy | [Live contribution and realtime](references/live-contribution-and-realtime.md) |
| Untrusted uploads, protocol controls, sandbox, quotas, patching | [Security and hostile input](references/security-and-hostile-input.md) |
| Queues, workers, retries, metrics, benchmark and capacity | [Operations and capacity](references/operations-and-capacity.md) |
| libavcodec/libavformat/libavfilter and language bindings | [libav and language bindings](references/libav-and-language-bindings.md) |
| File, VOD, live, packaging, playback and failover acceptance | [Verification runbooks](references/verification-runbooks.md) |

## Stop conditions

Stop and gather evidence when any of these is unknown:

- The target FFmpeg build or hardware capability.
- The source time base, frame-rate mode, color metadata, channel layout, or caption format.
- The target player/device compatibility matrix.
- The ownership and rotation boundary for encryption keys.
- The authorization to process, decrypt, inspect, or redistribute the media.
- A reproducible way to measure the claimed quality, throughput, latency, or cost outcome.

If current primary documentation or target runtime evidence is unavailable, state that the result is unverified and name the exact probe or test required.
