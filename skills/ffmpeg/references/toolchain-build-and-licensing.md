# Toolchain, build, and licensing

Treat the executable and its linked libraries as the product under test. A package name or FFmpeg major version does not establish enabled codecs, filters, protocols, license obligations, ABI, or driver compatibility.

## Capture the target

Run and retain:

```bash
ffmpeg -version
ffmpeg -buildconf
ffprobe -version
ffmpeg -hide_banner -encoders
ffmpeg -hide_banner -decoders
ffmpeg -hide_banner -filters
ffmpeg -hide_banner -formats
ffmpeg -hide_banner -protocols
ffmpeg -hide_banner -hwaccels
```

For every component used by the pipeline, query its own help:

```bash
ffmpeg -hide_banner -h encoder=libx264
ffmpeg -hide_banner -h encoder=libsvtav1
ffmpeg -hide_banner -h filter=scale
ffmpeg -hide_banner -h muxer=mov
ffmpeg -hide_banner -h muxer=hls
ffmpeg -hide_banner -h protocol=srt
```

Do not copy flags from another build until the target help shows them. Wrapper options, accepted values, defaults, and deprecated aliases change independently of a high-level feature name.

## Pinning and patch policy

For a production fleet, record:

- FFmpeg release and patch level or exact source commit.
- Configure arguments and compiler/linker versions.
- External library versions and linkage mode.
- Container image digest or package checksum.
- GPU driver, firmware, SDK/runtime, and device model.
- Enabled network protocols and device backends.
- SBOM, provenance, and rebuild procedure.

Use a supported release line and consume security/correctness patches deliberately. Development snapshots may contain fixes not yet released but also increase compatibility and reproducibility burden. Decide from threat exposure, required fixes, and regression evidence; do not equate either “latest release” or `master` with automatically safest.

Rebuild and rerun representative golden tests when any of these changes:

- FFmpeg or external codec/filter library.
- Compiler, libc, operating system, container base, or architecture.
- GPU driver, SDK, firmware, or hardware generation.
- Encoder preset defaults or model file such as VMAF.
- Packager, origin, CDN, player, or DRM component.

## Minimal build versus operational build

A smaller allowlisted build reduces attack surface and surprise, but it creates an explicit support matrix. Decide which demuxers, muxers, protocols, codecs, filters, devices, and libraries are required. Prove every intended path in CI after changing configure flags.

For hostile-upload workers, consider separate images for:

- Offline file analysis and transcode with no network protocols.
- Trusted live contribution with only required network protocols.
- Hardware workers with the minimum required device access.

Do not place general shell tools, cloud credentials, control-plane tokens, or broad filesystem mounts in the media worker image.

## License boundary

FFmpeg's effective license depends on build configuration and linked components:

- The default project configuration is primarily LGPL, subject to the project's exact legal guidance and component licenses.
- Enabling GPL components changes the resulting FFmpeg license obligations.
- Enabling `--enable-nonfree` produces a build the FFmpeg project identifies as not redistributable.
- Dynamic versus static linking, source-offer obligations, notices, modifications, app-store terms, patents, and codec royalties need product-specific legal review.

Never infer redistribution rights from “open source,” a package-manager install, a codec being playable, or a vendor SDK being downloadable. Capture `-buildconf`, dependency licenses, distribution model, and legal approval as release evidence.

## ABI and language bindings

libav major versions are compatibility boundaries. A CLI-compatible upgrade does not prove a binding, generated header, or dynamically linked service remains compatible.

- Build bindings against the headers for the deployed libraries.
- Check loaded shared-library paths in the release artifact.
- Run a start-up compatibility probe and an encode/decode smoke test.
- Pin binding versions only after verifying the FFmpeg major versions they support.
- Do not expose `AV*` ownership across an ABI boundary without an explicit lifetime contract.

See [libav and language bindings](libav-and-language-bindings.md).

## Release gate

A build is releasable only when:

- Its component inventory matches the allowlist.
- Required feature smoke tests pass on each target architecture and accelerator.
- License and notice artifacts correspond to the actual build.
- Known security advisories have been evaluated against enabled components and reachable inputs.
- Golden media tests show no unexplained timestamp, color, quality, metadata, or performance drift.
