# Packaging and streaming

Packaging is a relationship among encoded random access, timestamps, fragments, manifests, encryption signaling, origin behavior, CDN behavior, and player implementation. A manifest that parses is not sufficient.

## Choose the delivery contract

Define:

- HLS, LL-HLS, DASH, LL-DASH, CMAF, progressive file, or a product-specific profile.
- Target players, devices, operating systems, and browser versions.
- Codec/profile/level, audio, captions, HDR, and accessibility matrix.
- Segment and fragment duration policy.
- Live window, DVR, availability, hold-back, and clock synchronization policy.
- Startup, rebuffer, switch, and glass-to-glass latency objectives.
- Encryption scheme, key rotation, entitlement, and license behavior.

Verify the applicable RFC, Apple authoring requirements, DASH-IF guidance, and target-player behavior at implementation time.

## Encoder and packager alignment

For independent ABR switching:

- Align random-access timestamps across renditions.
- Keep segment/fragment boundaries compatible with the required profile.
- Decide closed-GOP, scene-cut, B-frame, and edit-list behavior deliberately.
- Maintain audio and subtitle timelines through boundaries.
- Verify the generated media, not only the encoder keyframe configuration.

An exact frame-count keyframe interval is safe only for known CFR output. Inspect actual keyframe timestamps and segment start samples.

## HLS and LL-HLS

For HLS, verify:

- Master-to-media playlist relationships and codec strings.
- Target duration, media sequence, discontinuities, independent segments, byte ranges, init maps, and end-list policy.
- Audio, subtitles, captions, language, default/autoselect/forced behavior.
- Encryption signaling and key retrieval policy.

For LL-HLS also verify the exact current requirements for partial segments, preload hints, blocking reload, rendition reports, server control, hold-back, cache behavior, and player support. Do not assert a universal minimum part duration. Measure origin and CDN request behavior at the chosen values.

## DASH and LL-DASH

Verify:

- MPD type, periods, adaptation sets, representations, segment templates/timelines, initialization segments, and content protection.
- Random-access and SAP requirements.
- Clock synchronization and availability-time behavior for live.
- Event streams, subtitles, audio roles, and accessibility descriptors.
- Player handling of timeline gaps, period transitions, and live-edge movement.

Low-latency DASH depends on encoder chunk emission, fragment structure, packager availability, origin transfer, CDN caching/forwarding, MPD timing, clock sync, and player scheduling. A chunk-duration setting cannot prove end-to-end latency.

## CMAF

CMAF constrains media packaging but does not guarantee one physical object or one universally playable presentation. Verify:

- Track and switching-set constraints.
- Codec and encryption compatibility.
- Fragment/chunk structure and random access.
- HLS and DASH signaling generated around the media.
- Player, CDN, and DRM compatibility for the exact profile.

Shared media may reduce duplication only when codecs, encryption scheme, segment boundaries, metadata, and client requirements truly align. Measure storage and cache behavior; do not promise an automatic percentage reduction.

## Encryption versus DRM

FFmpeg builds can expose container encryption primitives such as MOV/MP4 `cenc-aes-ctr` options. Query the actual muxer:

```bash
ffmpeg -hide_banner -h muxer=mov
```

That does not implement a complete DRM system. A production DRM workflow also requires:

- Key generation, storage, access control, rotation, and audit.
- Packaging policy and system-specific signaling.
- KID and key mapping.
- License server and entitlement logic.
- Widevine, PlayReady, FairPlay, or other system integration.
- Secure secret injection and redaction.
- Offline, renewal, expiration, revocation, and device-policy tests.

Never put raw content keys in process listings, logs, shell history, manifests, or durable job payloads. Prefer a packager and key-service integration designed for the required multi-DRM profile; validate with authorized real licenses and target devices.

## Origin and CDN

Validate:

- MIME types, cache keys, range requests, conditional requests, CORS, compression policy, and immutable object behavior.
- Live manifest freshness and cache control.
- Partial/chunked object forwarding for low latency.
- Signed URL/cookie behavior without leaking secrets.
- Multi-origin consistency and failover.
- Request amplification from parts, manifests, and rendition count.
- Purge, rollback, and stale-object behavior.

CDN product names and feature claims drift. Test the configured service and contract; do not preserve a vendor matrix as timeless skill truth.

## Validation stack

Use multiple independent layers:

1. `ffprobe` and decode-through for media structure.
2. Protocol/profile validators appropriate to HLS/DASH/CMAF.
3. Manifest-to-object traversal, including every rendition and language track.
4. Authorized decryption and license tests when encrypted.
5. Target player/device matrix.
6. Origin/CDN fault, cache, range, and low-latency tests.
7. QoE telemetry correlated to rendition, CDN, player, and media version.

Keep validator versions in evidence. Passing one validator does not override failed playback or violated product invariants.
