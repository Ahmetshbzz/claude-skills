# Media analysis and invariants

Probe before designing the transformation. Container metadata, codec metadata, decoded frames, packets, and player behavior are different evidence layers; use the layer that can prove the requirement.

## Machine-readable inventory

Start with JSON and keep stderr separate from structured output:

```bash
ffprobe -v error \
  -show_format \
  -show_streams \
  -show_programs \
  -show_chapters \
  -of json \
  input.mov
```

For a narrow automation boundary, request only required fields:

```bash
ffprobe -v error \
  -show_entries format=format_name,start_time,duration,bit_rate,size \
  -show_entries stream=index,codec_type,codec_name,profile,pix_fmt,width,height,r_frame_rate,avg_frame_rate,time_base,start_time,duration,color_range,color_space,color_transfer,color_primaries,channels,channel_layout,sample_rate:stream_tags=language,title \
  -of json \
  input.mov
```

Parse JSON with a typed application boundary. Numeric-looking fields may be strings, absent, `N/A`, non-finite, container-level estimates, or inconsistent with stream duration. Validate them before arithmetic.

## Build an invariant sheet

Record expected and allowed values for:

| Domain | Typical invariants |
|---|---|
| Container | format, brands, seekability, fragment structure, duration policy |
| Video | stream count, codec/profile/level, dimensions, SAR/DAR, pixel format, frame-rate mode |
| Time | start, duration, time base, monotonic DTS/PTS, discontinuity policy, A/V offset |
| Color | range, matrix, primaries, transfer, mastering display, content-light metadata |
| Audio | stream count, codec, sample rate, sample format, channel layout, language, loudness |
| Text/data | subtitle/caption format, language, disposition, SCTE-35 or other timed metadata |
| Packaging | segment/fragment boundaries, random access, manifest relationships, encryption signaling |

An invariant may be “preserve,” “normalize to X,” “drop intentionally,” or “reject.” Silence is not a policy.

## Frames, packets, and timestamps

Use packet inspection for mux/timestamp problems and decoded frames for content/frame properties:

```bash
ffprobe -v error -select_streams v:0 \
  -show_packets \
  -show_entries packet=pts,dts,pts_time,dts_time,duration_time,flags,pos,size \
  -of json \
  input.ts
```

```bash
ffprobe -v error -select_streams v:0 \
  -show_frames \
  -show_entries frame=best_effort_timestamp_time,pkt_duration_time,key_frame,pict_type,width,height,pix_fmt,color_range,color_space,color_transfer,color_primaries \
  -of json \
  input.mov
```

These can be expensive and produce large output. Bound the inspected interval or packet count for triage, then run a complete offline gate when the requirement covers the complete asset.

`r_frame_rate` is not proof of presentation cadence. Compare `avg_frame_rate`, timestamps, and decoded frame sequence. Do not convert VFR to CFR accidentally through an output frame-rate option or filter.

## Seeking and extraction

`-ss` takes a timestamp expression, not a percentage. Percentage-based extraction requires two steps:

1. Probe a finite, trustworthy duration.
2. Calculate and validate the timestamp in the application, then pass the resulting timestamp as a separate argument.

For unknown-duration, live, damaged, or discontinuous sources, a percentage is undefined. Choose another semantic such as the first independently decodable frame after a fixed time, or reject the request.

Input seeking and output seeking have different cost and accuracy behavior. Accurate output depends on demuxer seeking, decoder preroll, timestamp handling, codec structure, and placement of options. Verify the selected frame against an independently defined acceptance rule; do not rely on “fast” or “accurate” labels alone.

## Decode-through validation

Structural metadata can look valid while payload decode fails. Decode every required stream for artifact acceptance:

```bash
ffmpeg -v error -xerror -i output.mp4 -map 0 -f null -
```

Choose error policy deliberately. `-xerror` is useful for strict gates but can make tolerant playback behavior look like a hard failure; retain the exact error and decide whether the product permits concealment.

For frame accounting, compare expected duration/cadence and counted frames with known encoder behavior. `-count_frames` performs decoding work and is not a cheap metadata read:

```bash
ffprobe -v error -select_streams v:0 -count_frames \
  -show_entries stream=nb_read_frames \
  -of json \
  output.mp4
```

## Time and sync acceptance

Define:

- Which clock is authoritative at ingest.
- Whether negative timestamps, discontinuities, gaps, or overlaps are allowed.
- Maximum A/V skew at start, steady state, and end.
- Whether the output preserves source timeline or starts at zero.
- How encoder delay, decoder delay, edit lists, and audio priming are handled.

Do not apply `-fflags +genpts`, `-copyts`, `-start_at_zero`, `-vsync`, `-async`, or timestamp filters as generic repairs. Each changes timeline semantics. Reproduce the fault, choose the intended timeline, and compare packet/frame timestamps before and after.

## Evidence record

For every accepted artifact retain:

- Input and output probe summaries.
- FFmpeg version and command as an argument array with secrets removed.
- Exit status, warnings, decoded-error count, and resource metrics.
- Invariant assertion results.
- Representative visual/listening or player evidence when metadata cannot prove perception.
