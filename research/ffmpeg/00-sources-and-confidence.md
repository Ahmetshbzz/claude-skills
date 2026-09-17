# FFmpeg & Live Streaming — Sources & Confidence

Method: parallel web/documentation research (2026-06) across four domains — CLI transcoding/encoding, live protocols & delivery, programmatic libav*, and production streaming architecture/ops — plus five focused sweeps (ingest protocols, HLS/DASH/CMAF specs, FFmpeg packaging commands, ABR/DRM/SCTE-35/captions, latency/anti-patterns). No code was built or run; this is documentation analysis. The skill instructs the agent to re-verify version-sensitive details against current docs and to report actual command/ffprobe/player output before claiming success.

Version ground truth (firsthand from ffmpeg.org/download.html): **FFmpeg 8.1.2 "Hoare", 2026-06-17**; bundled libs libavutil 60 / libavcodec 62 / libavformat 62 / libavfilter 11 / libswscale 9 / libswresample 6.

## Confidence by area

| Area | Confidence | Notes / primary sources |
|---|---|---|
| FFmpeg 8.1.2 version, date, lib versions | [verified] | ffmpeg.org/download.html (firsthand) |
| 8.0/8.1 feature lists (Whisper, Vulkan codecs, D3D12 encoders, JPEG-XS, MPEG-H, drawvg) | [verified, secondary] | ffmpeg.org; Phoronix, 9to5Linux, Gigazine, AlternativeTo release coverage |
| CLI flags, `-map`, `-crf`/`-maxrate`/`-bufsize`, `-movflags`, HLS/DASH muxer options | [verified] | ffmpeg.org/ffmpeg.html, ffmpeg-formats.html; Ubuntu manpages |
| libx264/libx265 CRF/preset/2-pass, x265-params | [verified] | OTTVerse, vibbit, x264/x265 docs |
| SVT-AV1 CRF 1–63, presets 0–13, svtav1-params | [verified] | ffmpeg.party, ffmpeg-cookbook, SVT-AV1 docs |
| libaom `-b:v 0` requirement, VP9 `-b:v 0`, row-mt/tiles | [verified] | webmproject VP9 guide, AOM docs |
| HW accel pipelines (NVENC/QSV/VAAPI/VideoToolbox), `-hwaccel_output_format` | [verified] | ffmpeg.media, NVIDIA transcoding guide, ffmpeg-engineering-handbook |
| D3D12 (8.1) & Vulkan (8.0+) encoders/filters | [verified, secondary] | 8.1 release coverage |
| NVENC session limits (data-center uncapped, GeForce 12), T4/L4 density | [likely] | TechPowerUp, Fluence T4 benchmark |
| HDR→SDR zscale+tonemap chain | [verified] | binarytides, 32blog; libplacebo docs |
| loudnorm 2-pass EBU R128 | [verified] | ffmpeg loudnorm docs, dev.to writeups |
| `-ss` input vs output seek semantics; faststart vs fMP4 | [verified] | ffmpeg docs, mpegflow |
| GPL/LGPL/nonfree license boundary | [verified] | ffmpeg.org/legal.html |
| HLS RFC 8216 + rfc8216bis tags, version floors, LL-HLS parts/blocking-reload/preload-hint/skip | [verified] | datatracker RFC 8216, draft-pantos-hls-rfc8216bis-22, Apple WWDC2020 LL-HLS, forasoft deep-dive |
| MPEG-DASH MPD structure, codec strings, CENC UUIDs | [verified] | ISO/IEC 23009-1 summaries, DASH-IF IOP v5, forasoft |
| LL-DASH ATO/availabilityTimeComplete, ServiceDescription, UTCTiming | [verified] | DASH-IF LL-DASH CR, dash.js docs, bitmovin, forasoft |
| CMAF ISO/IEC 23000-19:2024 3rd ed. (native AV1), chunk/segment terms | [verified] | iso.org/standard/85623, wowza/bitmovin |
| SRT modes/latency(µs)/pbkeylen/passphrase, ARQ vs FEC | [verified] | Haivision SRT GitHub/IETF draft, srt docs |
| RIST profiles TR-06-1/2/3, NACK | [verified] | rist.tv, VSF TR-06, Wikipedia |
| WHIP RFC 9725 (Mar 2025); WHEP draft (implemented, not RFC) | [verified] | datatracker RFC 9725, draft-ietf-wish-whep |
| Enhanced RTMP (E-RTMP) codecs, OBS 30.1, Twitch | [verified] | veovera enhanced-rtmp, Twitch blog, OBS releases |
| Apple HLS authoring spec (192 kbps floor, 10%/200% rules, 24fps HEVC −20%) | [verified] | developer.apple.com HLS authoring spec |
| Per-title / context-aware encoding savings | [verified, vendor] | Bitmovin, Netflix TechBlog, FastPix, AWS QVBR |
| DRM: Widevine/PlayReady/FairPlay, CENC vs CBCS, L1/L3 SL3000/SL2000, EME/CDM | [verified] | Mux, castlabs, DoveRunner, Widevine docs |
| HLS AES-128 / SAMPLE-AES, EXT-X-KEY | [verified] | bitmovin docs, Dolby OptiView |
| Captions CEA-608/708, WebVTT flags, IMSC1 | [verified] | Mux, vidbeo, unified-streaming, Apple |
| SCTE-35 commands, HLS/DASH carriage, SSAI/CSAI/SGAI | [verified] | bitmovin SCTE-35 guide, AWS Elemental, Broadpeak, Dolby |
| ID3 timed metadata (TS PES / fMP4 emsg) | [verified] | AOM id3-emsg, Apple metadata spec |
| Media servers state: nginx-rtmp unmaintained; SRS/MediaMTX/OvenMediaEngine | [verified] | GitHub repos/commits, project docs |
| Managed pricing (Cloudflare Stream/Mux/AWS) | [likely] | LeanOps 2026 comparison, vendor pages, buildmvpfast |
| CMCD CTA-5004 / CMCD v2 / CMSD CTA-5006 | [verified] | AWS CMCD blog, einbliq, CTA specs |
| SMPTE 2022-7 / bonded SRT hitless | [verified] | Comprimato, Haivision |
| Latency tiers, glass-to-glass budgets, player-buffer dominance | [verified, multi-source] | forasoft, Mux, Wowza, Bitmovin, Gcore, StreamingMedia tests |
| libav send/receive API, AVChannelLayout, AVBufferRef, hwcontext | [verified] | ffmpeg.org/doxygen trunk, doc/examples |
| API migration old→new (decode_video2/init_packet/channels removed) | [verified] | doxygen, FFmpeg API changes |
| Bindings: astiav (n8.0), ffmpeg-next (8.1), rsmpeg (6/7), PyAV (17.x) | [verified] | GitHub/crates/PyPI pages, dates Jan–Jun 2026 |

## Caveats / unverified

- 8.1 feature specifics are aggregated partly from release-coverage articles (Phoronix/9to5Linux/Gigazine), reliable but secondary to a direct changelog read.
- Managed-service prices change frequently — treat the build-vs-buy table as order-of-magnitude, re-check vendor pricing before quoting.
- FFmpeg native LL-HLS partial-segment (`EXT-X-PART`) support is incomplete/experimental across versions; production LL-HLS typically uses an LL-aware origin or dedicated packager. Verify against the target FFmpeg build.
- rav1e (`librav1e`, `-qp` 0–255) details are lower-confidence; not separately deep-verified.
- NVENC density numbers are card- and mode-dependent; benchmark on the actual target GPU.

## Key source URLs (representative)

ffmpeg.org/download.html · ffmpeg.org/ffmpeg.html · ffmpeg.org/ffmpeg-formats.html · ffmpeg.org/legal.html · ffmpeg.org/doxygen/trunk · datatracker.ietf.org/doc/html/rfc8216 · draft-pantos-hls-rfc8216bis-22 · datatracker.ietf.org/doc/rfc9725 (WHIP) · developer.apple.com/documentation/http-live-streaming/hls-authoring-specification-for-apple-devices · dashif.org/guidelines/iop-v5 · iso.org/standard/85623 (CMAF 2024) · github.com/Haivision/srt · rist.tv · veovera.org/docs/enhanced · github.com/ossrs/srs · github.com/bluenviron/mediamtx · github.com/AirenSoft/OvenMediaEngine · developer.nvidia.com/blog/nvidia-ffmpeg-transcoding-guide · bitmovin.com/blog/scte-35-guide · castlabs.com/drm-guide · aomediacodec.github.io/id3-emsg · aws.amazon.com/blogs/networking-and-content-delivery (CMCD) · github.com/asticode/go-astiav · lib.rs/crates/ffmpeg-next · pypi.org/project/av
