# libav and language bindings

Use libav libraries when a process boundary cannot meet latency, memory-sharing, custom I/O, or integration requirements. The API increases ownership, ABI, cancellation, and thread-safety responsibilities; it is not automatically faster than a well-designed FFmpeg process.

## Version and ABI

Capture the compile-time and runtime versions of:

- `libavutil`
- `libavcodec`
- `libavformat`
- `libavfilter`
- `libswscale`
- `libswresample`

Build against the target release headers and test against the exact deployed shared libraries. Major library versions are compatibility boundaries. Do not mix structs or ownership across independently linked FFmpeg copies.

## Resource ownership

For every `AV*` object document:

- Allocator and owning scope.
- Borrowed versus owned references.
- Refcount operation where applicable.
- Thread that may access or release it.
- Cleanup path for success, error, cancellation, and partial initialization.

Use the matching `av_*_free`, `av_packet_unref`, `av_frame_unref`, buffer unref, and I/O close functions. Do not rely on process exit in a long-running service.

## Decode and encode state machines

Modern codec loops use send/receive APIs:

```text
read packet
→ send packet to decoder
→ receive every available frame until EAGAIN
→ transform
→ send frame to encoder
→ receive every available packet until EAGAIN
→ rescale timestamps
→ mux packet
```

At end of input, send a null packet/frame as required to drain delayed output, then receive until EOF. Handle `EAGAIN` as state-machine flow, not data loss or a retryable infrastructure error. Preserve the exact negative error and convert it with `av_strerror` for bounded diagnostics.

Never assume one input packet produces one frame or one input frame produces one packet.

## Time bases

Track time bases for demuxed stream, decoded frame, filter graph, encoder, and muxed stream. Rescale at explicit boundaries with appropriate rounding. Set or preserve:

- Frame PTS in the encoder time base.
- Packet PTS, DTS, and duration in the output stream time base.
- Monotonicity and reorder behavior required by the muxer.

Do not copy integer timestamps between different time bases. Test long durations and non-integer frame rates to expose cumulative rounding drift.

## Format and filter graphs

- Negotiate or assert pixel/sample formats, dimensions, sample rate, channel layout, and time base.
- Build filter sources/sinks with complete media parameters.
- Drain graph output correctly.
- Reinitialize or reject midstream format changes according to product policy.
- Bound frames buffered by temporal filters and fan-out.
- Preserve side data and metadata only when semantically valid after processing.

## Custom I/O and cancellation

Use interrupt callbacks or equivalent application control for blocking demux/network operations. Propagate deadline and cancellation into:

- Open/probe.
- Read and seek.
- Decode/filter/encode loops.
- Mux writes and trailer.
- External storage or network callbacks.

Callbacks must be thread-safe, fast, and valid for the entire operation lifetime. A cancelled write may leave an invalid container; publish only after independent validation.

## Concurrency

- Do not share a context across threads unless the matching API contract permits it.
- Keep per-pipeline ownership simple; use message passing between bounded stages when concurrency is required.
- Account for codec-internal threads before multiplying pipeline workers.
- Avoid holding application locks across libav calls that can block or invoke callbacks.
- Make shutdown order explicit so producers cannot write into destroyed consumers.

## Error boundary

Classify errors into:

- Invalid or unsupported input.
- Corrupt media or decoder failure.
- Unsupported requested output/capability.
- Resource limit or cancellation.
- Network/storage dependency.
- Device/driver failure.
- Programming or invariant violation.

Return structured application errors and keep libav details as cause/context. Never expose memory addresses, secrets, raw URLs, or unbounded demuxer metadata.

## Language bindings

### Rust

- Prefer a maintained binding that declares support for the deployed libav majors.
- Keep raw pointers and `unsafe` inside a small reviewed module.
- Encode ownership and thread restrictions in safe wrapper types where sound.
- Do not invent `Send` or `Sync` implementations to satisfy the compiler.
- Run Miri for wrapper logic that does not require unsupported FFI execution, and use sanitizer/native tests for the actual boundary.

### Go

- cgo calls cross a scheduler and ownership boundary; obey pointer-passing rules.
- Keep C-owned memory out of Go-managed long-lived references.
- Avoid calling Go through C callbacks without a documented safe bridge.
- Benchmark cgo overhead only in the actual call pattern.

### Python

- Verify wheel/library ABI and platform support.
- Keep native buffers alive for the complete view lifetime.
- Do not assume Python cancellation interrupts a blocking native call.
- Move long native operations off the event loop and enforce process-level isolation for hostile input where appropriate.

### C and C++

- Use one cleanup path or RAII wrappers with exact deleters.
- Prevent exceptions from crossing C ABI boundaries.
- Compile with warnings and applicable sanitizers in test builds.
- Fuzz the application wrapper and custom parsers, not only upstream FFmpeg.

## Test matrix

- Empty, truncated, malformed, multi-stream, VFR, long-GOP, B-frame, discontinuous, HDR, multichannel, subtitle, and metadata-heavy inputs.
- Flush/drain, midstream parameter change, cancellation, deadline, and I/O failure at each stage.
- Leak and use-after-free tests across repeated jobs.
- Timestamp and frame/sample accounting.
- ABI smoke test on every deployment image and architecture.
