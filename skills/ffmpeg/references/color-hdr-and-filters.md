# Color, HDR, and filters

Color correctness requires the decoded samples, metadata, transforms, encoder, container signaling, player, operating system, and display to agree. “10-bit,” “BT.2020,” or “HDR codec” alone proves nothing.

## Capture the color state

Inspect and retain:

- Pixel format, bit depth, chroma subsampling, alpha semantics.
- Full or limited range.
- Matrix coefficients.
- Color primaries.
- Transfer characteristics.
- Chroma location.
- Mastering-display and content-light metadata.
- ICC profile or container-specific color atoms where applicable.
- Dolby Vision or other dynamic metadata profile and layer structure, when authorized and supported.

Compare container/stream signaling with decoded-frame properties. Missing, conflicting, or implausible metadata requires a source-of-truth decision; do not “fix” it by assigning tags without knowing how samples were encoded.

## Transform contract

Every transform should state:

```text
input sample format + input color interpretation
→ processing color space and precision
→ scaling/tone/gamut operation
→ output sample format + output color signaling
```

Make range conversion, matrix conversion, transfer linearization, gamut mapping, tone mapping, dithering, and chroma resampling explicit. Query the installed filter help because accepted options and hardware paths vary.

Useful discovery:

```bash
ffmpeg -hide_banner -h filter=scale
ffmpeg -hide_banner -h filter=zscale
ffmpeg -hide_banner -h filter=colorspace
ffmpeg -hide_banner -h filter=tonemap
ffmpeg -hide_banner -h filter=libplacebo
```

Do not assume these filters exist in every build.

## Scaling

Choose a scaler from target quality, ringing/aliasing tolerance, chroma behavior, performance, and hardware path. The named kernel alone does not establish quality.

- Preserve display aspect ratio intentionally; distinguish coded dimensions, sample aspect ratio, and display aspect ratio.
- Define odd-dimension behavior for subsampled formats.
- Validate interlaced scaling separately.
- Avoid unnecessary format conversions before and after scale.
- Include graphics, fine text, animation, and high-motion texture in review.

## HDR handling

### Preserve HDR

For HDR-to-HDR:

- Keep sufficient bit depth and compatible chroma format.
- Preserve or deliberately regenerate static metadata.
- Confirm transfer, primaries, matrix, and range signaling at stream and container levels.
- Verify encoder capability and target decoder/display behavior.
- Decode the output and inspect frame properties; then test representative playback.

Metadata copying is unsafe when pixel values changed through scale, tone, gamut, exposure, or compositing. Recompute or remove metadata according to an explicit policy.

### Tone-map HDR to SDR

Define:

- Target SDR color space and nominal display.
- Peak assumptions and source metadata fallback.
- Tone-mapping operator and parameters.
- Gamut mapping and highlight/clipping policy.
- Processing precision and dithering.

Review dark detail, specular highlights, saturated colors, skin tones, subtitles/graphics, and scene transitions. A single VMAF number cannot validate tone mapping.

### Dolby Vision and dynamic metadata

Support differs by profile, base/enhancement layer, container, decoder, encoder, bitstream filter, and licensed tooling. Query the exact release and target chain. Do not promise profile conversion or metadata preservation from a generic “Dolby Vision supported” claim.

## Filtergraph engineering

- Label pads in complex graphs.
- Make split/fan-out and format transitions visible.
- Escape at the argument-array/API boundary; do not concatenate untrusted filter text.
- Bound frames and queues around filters with temporal history.
- Understand filters that buffer, reorder, duplicate, drop, synthesize, or retimestamp frames.
- Query whether a filter is timeline-aware and hardware-frame compatible.
- Verify graph output formats before encoder selection.

For multi-output ladders, compare a shared decode/filter fan-out with independent processes. Shared work can reduce compute but increases failure blast radius, memory pressure, and graph complexity.

## Alpha and compositing

Define straight versus premultiplied alpha, processing precision, transfer space, and output codec/container support. Compositing in a nonlinear transfer space can produce edge and brightness errors. Verify decoded alpha and player behavior; many delivery paths discard or reinterpret it.

## Verification

- Probe input and output color fields.
- Inspect representative decoded frames and metadata side data.
- Use scopes or pixel sampling where they answer a defined invariant.
- Compare on calibrated reference equipment for mastering claims; otherwise name the limited display environment.
- Test actual target players because color-management behavior is outside the encoded file.
- Treat unexplained color metadata changes as release blockers.
