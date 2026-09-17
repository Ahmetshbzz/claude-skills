# Audio, captions, and timed metadata

Audio and timed data are first-class media. A valid video stream does not make a deliverable complete.

## Audio inventory

Record per stream:

- Codec/profile, sample format, sample rate, bitrate.
- Channel count and channel layout.
- Language, title, default/forced disposition, role, accessibility metadata.
- Start time, duration, priming/encoder delay, and A/V offset.
- Loudness and true peak where the product specifies them.

Do not infer layout from channel count. Reject or explicitly map ambiguous layouts.

## Resampling and synchronization

Define the master clock and acceptable skew. Resampling, dropping/inserting samples, timestamp rewriting, or padding changes semantics and must be observable.

- Use an explicit output sample rate and layout only when required.
- Keep high-quality intermediate precision through filters.
- Bound correction; an unlimited async resampler can hide a broken ingest clock.
- Check start, steady-state, and end-of-program sync.
- Test discontinuities and splice boundaries.

## Loudness

Choose a normative target such as an applicable EBU R 128 or product profile based on distribution requirements. State program boundaries, gating, channel layout, target integrated loudness, loudness range policy, and maximum true peak.

For deterministic file normalization:

1. Measure the complete program with the installed `loudnorm` filter.
2. Parse the structured measurement output with a strict application parser.
3. Feed measured values into the normalization pass.
4. Re-measure the produced asset and assert the allowed tolerance.

Do not scrape human log text with a fragile regular expression. Do not treat live one-pass normalization as equivalent to complete-program two-pass analysis. Keep limiter behavior and artistic approval in scope.

Query actual options:

```bash
ffmpeg -hide_banner -h filter=loudnorm
ffmpeg -hide_banner -h filter=ebur128
```

## Codec and delivery decisions

AAC, HE-AAC, Opus, AC-3/E-AC-3, FLAC, PCM, and immersive formats have different client, container, latency, licensing, and channel-layout constraints. Verify the target matrix and exact encoder implementation.

Test:

- Decode on every target class.
- Language and role selection.
- Downmix behavior and metadata.
- Gapless/priming behavior for concatenation or music.
- Segment boundary continuity.
- Silence, clipping, true peak, phase, and channel order.

## Subtitles and captions

Distinguish:

- Embedded bitmap or text subtitle streams.
- CEA-608/708 captions carried in video or container structures.
- WebVTT and TTML/IMSC sidecar or segmented text.
- Burned-in text, which is no longer selectable or accessible.

Conversion may lose positioning, styling, roll-up behavior, service selection, timing precision, or accessibility semantics. Build a feature matrix before conversion and verify on the actual player.

Preserve and test:

- Language, kind, label, default/forced state.
- Multiple services and accessibility roles.
- Cue timing across discontinuities and segment boundaries.
- Overlap, line breaks, positioning, styling, and character encoding.
- Live cue latency and late-arrival behavior.

OCR of bitmap subtitles is content recognition, not a lossless format conversion; report confidence and require review.

## SCTE-35 and timed metadata

SCTE-35, ID3, emsg, daterange, and vendor metadata can be carried, translated, or regenerated at different layers. Identify the source message, time base, splice semantics, segmentation descriptors, expected packaging signal, and downstream consumer.

Do not claim preservation because a data stream remains present. Decode and compare required message fields and timing. For ad workflows test:

- Scheduled, immediate, cancel, and overlapping events.
- Encoder keyframe response and packager boundary behavior.
- Manifest signaling.
- Ad decision and player interpretation.
- Event deduplication and failover.

## Acceptance evidence

- Probe all audio/text/data streams and dispositions.
- Decode or render each required stream.
- Re-measure loudness and true peak.
- Compare A/V and cue timing to explicit tolerances.
- Exercise language, accessibility, and forced-subtitle selection on target players.
- Preserve a rights-safe sample for every supported caption and metadata profile.
