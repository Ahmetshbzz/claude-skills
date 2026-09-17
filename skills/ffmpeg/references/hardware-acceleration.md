# Hardware acceleration

Hardware acceleration is a pipeline property, not an encoder suffix. Decode, frame allocation, filters, transfers, encode, driver scheduling, session limits, and output quality must be evaluated together.

## Discover the installed path

```bash
ffmpeg -hide_banner -hwaccels
ffmpeg -hide_banner -encoders
ffmpeg -hide_banner -decoders
ffmpeg -hide_banner -filters
```

Then query the chosen components, for example:

```bash
ffmpeg -hide_banner -h encoder=h264_nvenc
ffmpeg -hide_banner -h encoder=hevc_qsv
ffmpeg -hide_banner -h encoder=h264_vaapi
ffmpeg -hide_banner -h encoder=h264_videotoolbox
ffmpeg -hide_banner -h encoder=h264_amf
```

An encoder appearing in the list does not prove a usable device, compatible driver, supported profile, sufficient session capacity, or working filter path.

## Model the frame path

Draw the path explicitly:

```text
demux → decode surface → hardware/software filters → format conversion
      → device transfer → encoder surface → encode → mux
```

For every edge record:

- Memory domain and device.
- Pixel format and bit depth.
- Whether a copy, map, synchronization, or download/upload occurs.
- Queue depth and ownership.
- Failure and fallback behavior.

“Zero-copy” is valid only when measured and when the complete required path stays in compatible device memory. A hardware decode plus software-only filter plus hardware encode can be slower than an intentional CPU path.

## Capability dimensions

Validate, per device generation and driver:

- Codec, profile, level, bit depth, chroma, resolution, frame rate.
- Decode and encode concurrency.
- Rate-control and lookahead modes.
- B-frames, references, GOP controls, intra refresh, ROI, HDR metadata.
- Supported hardware filters and format transitions.
- Interlaced and field handling.
- Multipass semantics.
- Device loss, reset, and error reporting.

Do not assume the same FFmpeg option exists across NVENC, QSV, VAAPI, VideoToolbox, AMF, D3D12, or Vulkan paths. Do not translate preset names or numeric quality values across implementations.

## Platform notes

### NVIDIA

FFmpeg wrappers depend on the installed driver, Video Codec SDK compatibility, GPU generation, build flags, and external headers. Current NVENC can expose multipass modes; these are not automatically equivalent to classic file-level two-pass encoding. Query encoder help and the matching NVIDIA guide.

Measure copy engines, decoder/encoder engines, GPU filters, memory bandwidth, CPU feeder overhead, and session policy. A utilization percentage from one engine is not whole-pipeline saturation.

### Intel QSV and VAAPI

QSV and VAAPI may share hardware while presenting different APIs, surfaces, filters, and driver behavior. Verify oneVPL/media-driver versions, device nodes, permissions, pixel formats, and mapping behavior. Do not assume a container with `/dev/dri` access is safely isolated.

### Apple VideoToolbox

Capabilities vary by hardware, operating system, codec, profile, real-time mode, and framework behavior. Query FFmpeg encoder help and test the target Apple device. Flags such as software fallback can change evidence: a successful encode may no longer prove hardware execution.

### AMD AMF and other backends

Validate driver/runtime availability and target platform support. FFmpeg release notes may add memory mapping or codec features without making them available on every installed device.

## Fallback policy

Fallback must be explicit:

- Fail closed when hardware execution is a contractual capacity or latency requirement.
- Use a measured software fallback only when queue and SLO impact are bounded.
- Emit the selected implementation, device, driver, and fallback reason as structured telemetry.
- Prevent retry loops that repeatedly reset a failing device or overload CPU.

Never infer hardware use from process success or encoder name alone. Collect backend initialization logs and device metrics appropriate to the platform.

## Benchmark matrix

At minimum vary:

- Codec/profile/bit depth.
- Resolution and frame rate.
- Content complexity.
- Preset/rate-control/lookahead/B-frame configuration.
- Decode and filter path.
- Concurrent sessions and mixed workloads.
- Thermal steady state and sustained duration.

Measure output quality, bytes, real-time factor, per-stage latency, p95/p99 job time, CPU, device engines, memory, transfers, power if relevant, errors, and recovery. Report the lowest stable capacity that satisfies all gates; do not publish a vendor maximum as production density.

## Operational controls

- Assign devices explicitly or through a scheduler that understands compatible capabilities.
- Bound jobs per device and memory domain.
- Drain unhealthy devices; do not keep scheduling after repeated reset or corruption.
- Separate device health from individual media failure.
- Pin and canary driver upgrades with golden media.
- Make CPU fallback capacity visible in admission control.
- Validate tenant isolation when devices or device nodes are shared.
