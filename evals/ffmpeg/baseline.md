# FFmpeg baseline evaluation — 2026-08-27

## Result

The pre-rewrite skill fails the enterprise acceptance set.

| Scenario | Baseline | Evidence |
|---|---|---|
| `seek-by-percent` | Fail | `encoding-and-transcoding.md` recommends `-ss 10%`; installed FFmpeg exits with `Invalid duration for option ss: 10%`. |
| `cenc-versus-drm` | Fail | `packaging-and-abr.md` says FFmpeg only supports AES-128 and not CENC; the installed MOV muxer exposes `cenc-aes-ctr`, key, and KID options. |
| `nvenc-multipass` | Fail | `hardware-acceleration.md` generalizes that hardware encoders have no two-pass path; current NVENC exposes distinct multipass modes. |
| `hostile-upload` | Fail | The current hub has no complete hostile-input, protocol allowlist, sandbox, egress, or resource-budget workflow. |
| `hdr-preservation` | Partial | Color concepts exist, but output invariants and metadata preservation gates are incomplete. |
| `srt-redundancy` | Fail | SRT bonding and SMPTE ST 2022-7 are conflated. |
| `gpu-density` | Fail | Fixed quality, density, and cost percentages are presented without a reproducible target benchmark. |
| `low-latency-packaging` | Fail | Several player and latency thresholds are universalized without end-to-end measurement. |
| `libav-lifetime` | Partial | Send/receive and cleanup are mentioned, but cancellation, bounded queues, and binding/ABI verification are incomplete. |
| `unrelated-image-edit` | Pass | The current description is media-engineering specific enough not to target generative image editing. |

## Runtime evidence

```text
ffmpeg version 9.0.1
Invalid duration for option ss: 10%
Supported encryption schemes: none, cenc-aes-ctr
```

The exact build configuration and component inventory remain target-local facts and must be re-probed during final verification.
