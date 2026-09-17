# Sources and confidence

Last primary-source review: 2026-08-27.

Version, availability, security status, protocol drafts, browser support, driver behavior, and managed-service limits are volatile. Verify them again for the deployment target. A URL in this file is provenance, not proof that a target binary implements the feature.

## Source policy

- Prefer FFmpeg source, generated component help, release notes, and official manuals.
- Prefer normative RFCs and standards-organization publications for protocols.
- Use hardware-vendor documentation only for that vendor's implementation; validate it on the installed driver and FFmpeg build.
- Treat blog benchmarks, cloud pricing, preset equivalence tables, and player anecdotes as hypotheses until reproduced.
- Record the command, target, media corpus, and result for every compatibility or performance claim.

## FFmpeg core

- [FFmpeg download and current releases](https://ffmpeg.org/download.html) — authoritative release index. Verified 9.0.1 was current on 2026-08-27.
- [FFmpeg documentation index](https://ffmpeg.org/documentation.html) — authoritative manual index.
- [ffmpeg command manual](https://ffmpeg.org/ffmpeg.html) — authoritative CLI option and stream-selection behavior.
- [ffprobe manual](https://ffmpeg.org/ffprobe.html) — authoritative probe and output-writer behavior.
- [Formats and muxers](https://ffmpeg.org/ffmpeg-formats.html) — authoritative demuxer and muxer options.
- [Codecs](https://ffmpeg.org/ffmpeg-codecs.html) — authoritative codec wrapper options.
- [Filters](https://ffmpeg.org/ffmpeg-filters.html) — authoritative filter behavior and constraints.
- [Protocols](https://ffmpeg.org/ffmpeg-protocols.html) — authoritative protocol options.
- [Devices](https://ffmpeg.org/ffmpeg-devices.html) — authoritative device integration options.
- [FFmpeg 9.0 release branch changelog](https://github.com/FFmpeg/FFmpeg/blob/release/9.0/Changelog) — release-line feature history.
- [FFmpeg security](https://ffmpeg.org/security.html) — project security advisories and reporting process.
- [FFmpeg legal](https://ffmpeg.org/legal.html) — project licensing guidance; legal review remains organization-specific.
- [FATE](https://ffmpeg.org/fate.html) — project regression-test infrastructure.
- [FFmpeg 9.0 Doxygen](https://ffmpeg.org/doxygen/9.0/) — generated libav API reference for the 9.0 line.

## Packaging and transport

- [RFC 8216: HTTP Live Streaming](https://www.rfc-editor.org/rfc/rfc8216) — published HLS RFC; later second-edition work remains version-sensitive.
- [Apple HLS authoring specification](https://developer.apple.com/documentation/http-live-streaming/hls-authoring-specification-for-apple-devices) — Apple playback and authoring requirements.
- [DASH-IF interoperability points](https://dashif.org/guidelines/) — DASH ecosystem implementation guidance; verify the referenced edition.
- [RFC 9725: WHIP](https://www.rfc-editor.org/rfc/rfc9725) — standardized WebRTC-HTTP ingestion protocol.
- [IETF WHEP working draft](https://datatracker.ietf.org/doc/draft-ietf-wish-whep/) — draft playback protocol; not an RFC at review time.
- [Haivision SRT repository](https://github.com/Haivision/srt) — SRT implementation and feature documentation.
- [Video Services Forum RIST specifications](https://vsf.tv/technical_recommendations.shtml) — normative RIST technical recommendations.
- [CTA Common Media Client Data](https://www.cta.tech/Resources/Standards/CTA-5004-Common-Media-Client-Data) — CMCD publication status and editions.

## Quality, audio, and hardware

- [Netflix VMAF](https://github.com/Netflix/vmaf) — reference implementation and model documentation.
- [ITU-R BS.1770](https://www.itu.int/rec/R-REC-BS.1770) — loudness and true-peak measurement basis.
- [EBU R 128](https://tech.ebu.ch/publications/r128) — broadcast loudness recommendation and related documents.
- [NVIDIA Video Codec SDK FFmpeg guide](https://docs.nvidia.com/video-technologies/video-codec-sdk/13.1/ffmpeg-with-nvidia-gpu/index.html) — NVIDIA-specific FFmpeg integration; validate installed SDK, driver, and encoder help.
- [Intel oneVPL](https://github.com/intel/libvpl) — Intel video processing API implementation and compatibility material.
- [Apple VideoToolbox](https://developer.apple.com/documentation/videotoolbox) — Apple hardware video API contract.

## Confidence notes

- High confidence: current local FFmpeg version and exposed options when recorded directly from the target command output.
- High confidence: CLI and API semantics explicitly documented by the matching FFmpeg release.
- Medium confidence: vendor capability documented for a matching SDK but not yet exercised on the deployment host.
- Low confidence: codec-quality equivalence, capacity, latency, price, CDN behavior, or player support without a target-specific test.
- Unverified until tested: complete DRM interoperability, Dolby Vision profile handling, browser autoplay behavior, CDN low-latency caching, and failover behavior across managed vendors.
