# Encoding and quality

Encoding is a constrained optimization problem over compatibility, perceptual quality, bitrate, latency, throughput, power, and cost. There is no universal codec, CRF, preset, or ladder.

## Decision order

1. Enumerate target players, devices, browsers, operating systems, decoders, and container/package support.
2. State quality and bitrate constraints per content class.
3. State latency and random-access requirements.
4. State encode throughput, concurrency, energy, and cost constraints.
5. Select candidate codecs and implementations available on the actual build.
6. Benchmark representative clips and validate complete artifacts on target playback.

Codec-level guidance is conditional:

- H.264/AVC usually has the broadest legacy playback reach.
- HEVC can improve compression and HDR deployment fit but licensing and client support differ by product.
- AV1 can improve compression at higher encode cost; hardware decode and encode availability must be measured for the target fleet.
- VP9 remains relevant in some web and device matrices.
- ProRes, DNxHR, JPEG 2000, FFV1, and lossless modes serve mezzanine, editing, archival, or analysis needs rather than the same delivery objective.

Never present codec efficiency percentages without corpus, encoder version, preset, metric, operating point, and confidence interval.

## Rate-control modes

Choose from the requirement, not habit:

- Constant-quality modes optimize quality with variable bitrate; they do not guarantee file size or delivery peak.
- Constrained quality adds VBV or bitrate constraints for delivery and decoder/network limits.
- Average bitrate targets throughput or size but needs buffer and peak policies.
- Classic two-pass can improve file-level bit allocation when the implementation supports it and latency permits.
- Hardware “multipass” may mean additional per-frame analysis rather than classic first-pass statistics; query the encoder help and vendor documentation.
- Constant bitrate is an operational envelope, not proof that every short window is identical.

Record all rate-control parameters and inspect actual bitrate over the windows that matter to the delivery system.

## GOP and random access

GOP design affects compression, seeking, segment independence, recovery, latency, and ad insertion.

Define:

- Maximum keyframe interval in time, not only frame count.
- Whether closed GOP and independent segments are required.
- Scene-cut behavior and whether it may create unaligned random-access points.
- B-frame and reference-frame constraints from decoder and latency budgets.
- IDR/CRA requirements for the target codec and packager.
- Alignment across renditions for ABR switching.

Derive frame counts from the actual output cadence only when CFR is guaranteed. For VFR or uncertain cadence, validate keyframe timestamps directly.

## Ladder construction

Start from a measured corpus, not a fixed resolution table:

- Partition representative content by motion, texture, animation, grain/noise, darkness, graphics/text, and frame rate.
- Encode candidate resolution/bitrate/preset points.
- Measure quality at a common display or upscaling condition.
- Remove dominated points that cost more bitrate without useful quality gain.
- Enforce device, decoder-level, CDN, storage, and business constraints.
- Validate switching, startup, rebuffering, and player selection behavior.

Per-title and content-aware methods are useful only when the analysis cost, model behavior, and operational fallback are understood. Keep a safe default ladder for analysis failure.

## Objective and subjective quality

Use objective metrics as instruments, not verdicts:

- VMAF depends on model, preprocessing, scale, color handling, frame alignment, and content domain.
- PSNR measures signal error and can disagree with perception.
- SSIM-family metrics capture structural similarity but retain domain limitations.
- Bit-exact or lossless comparison is appropriate only when the requirement is actual signal preservation.

Before comparing:

- Align frames and timestamps.
- Define reference scaling and chroma/color conversions.
- Reject or explicitly handle dropped, duplicated, or reordered frames.
- Record metric model and version.
- Review worst clips and failure regions visually on calibrated or representative displays.

Do not compare HDR through an accidental SDR conversion. State the comparison color space and display transform.

## Grain, denoise, and preprocessing

Denoise, sharpen, deband, deinterlace, and grain synthesis change the source. They may improve a metric while damaging intent or text. Treat them as product decisions with content-class evaluation.

- Detect interlace and field order from frames; do not trust a single metadata flag.
- Preserve or reconstruct film grain only when codec/toolchain/player support and artistic review justify it.
- Avoid sharpening halos and temporal instability.
- Include animation, UI capture, subtitles, credits, and hard edges in the corpus.

## Reproducible benchmark record

For every candidate record:

- Source checksum and rights-safe corpus identifier.
- FFmpeg/build, encoder library, hardware, driver, and command arguments.
- Warm-up, run count, wall time, CPU/GPU utilization, memory, power if relevant, and thermal state.
- Output bytes, bitrate distribution, keyframe structure, decode errors, and invariant results.
- Quality metric distribution and reviewed worst cases.
- Real-time factor and sustained concurrency, including tail latency.

A recommendation is production-ready only when the winning point satisfies compatibility and artifact gates, not merely the average metric.
