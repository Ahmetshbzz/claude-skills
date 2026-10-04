# Sources and confidence

Last primary-source review: 2026-09-19. NDK, compilers, and obfuscation tooling change with every release; read the library's actual build properties on each target.

## Primary sources

- [Arm ABI — aarch64 AAPCS64](https://github.com/ARM-software/abi-aa) — the normative definition of argument and return registers; the basis for the register table here.
- [Android JNI tips](https://developer.android.com/training/articles/perf-jni) — the JNI boundary, `RegisterNatives`, local references.
- [Android NDK — ABI guide](https://developer.android.com/ndk/guides/abis) — `arm64-v8a` and architecture packaging.
- [Ghidra](https://ghidra-sre.org/) — open-source decompiler with ELF and arm64 support.
- [OLLVM](https://github.com/obfuscator-llvm/obfuscator) — the reference implementation of control flow flattening, bogus control flow, and instruction substitution.
- [Frida JavaScript API](https://frida.re/docs/javascript-api/) — `Interceptor`, `Module`, `Memory`, `Process.enumerateModules`. Note that Frida 17 removed the static `Module.findExportByName` and `Module.findBaseAddress`; see `frida-hooking-patterns` for the migration table.
- [Frida releases](https://github.com/frida/frida/releases) — the device `frida-server` must match the host version exactly.
- [LIEF](https://lief.re/) — ELF parsing and editing for programmatic analysis.
- [OWASP MASTG](https://mas.owasp.org/MASTG/) — the mobile testing methodology index.

## Confidence

- **High** — the function was verified at runtime: address, how it was found (symbol / table / offset / pattern), and the observed behaviour are all recorded.
- **Medium** — inferred from reading assembly, not verified at runtime; or the finding rests on a single library version.
- **Low** — an offset, symbol, or pattern written from recollection; or a finding carried over from a different build.

## Reverification triggers

NDK or compiler version, library version, obfuscation tool and pass set, architecture (`arm64-v8a` / `armeabi-v7a`), and any change in the `RegisterNatives` table structure.

**Offsets are never carried across versions under any circumstances.** Storing one and reusing it attaches to the wrong function in the next build — a silent and hard-to-diagnose error.
