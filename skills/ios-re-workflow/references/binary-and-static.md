# Binary Analysis and Static Symbol Recovery

## 1. Decryption (mandatory first step)

An App Store binary is FairPlay encrypted. While encrypted, `otool` and Ghidra produce meaningless output — `__TEXT` is decrypted in memory, not on disk.

**Check:**
```
otool -l Payload/App.app/App | grep -A4 LC_ENCRYPTION_INFO
# cryptid 1 -> encrypted; cryptid 0 -> decrypted
```

**Decryption paths:**
- `frida-ios-dump` — spawns the app on a jailbroken device, reads the decrypted segments out of memory, writes a new IPA.
- `bagbak` — same approach, Node-based; depends on the Frida version.
- Manual: run the app, read the `__TEXT` offset and size from `LC_ENCRYPTION_INFO_64`, dump it from memory, write it back into the file, and set `cryptid` to 0.

Decryption requires a jailbreak. Without one: repackage with Gadget and re-sign with your own certificate — which means you are analysing your signed copy, not the original binary.

## 2. Mach-O structure — what to read

```
otool -hv <bin>          # header: magic, cputype, ncmds, flags (PIE, etc.)
otool -l <bin>           # load commands
otool -L <bin>           # linked dynamic libraries
otool -Iv <bin>          # indirect symbols
nm -m <bin>              # all symbols, including mangled Swift
nm -u <bin>              # undefined symbols (external dependencies)
lipo -info <bin>         # architecture list; lipo -thin arm64 -o out <bin>
codesign -d --entitlements - <bin>
```

The load commands that matter:

| Command | What it tells you |
|---|---|
| `LC_SEGMENT_64` | Bounds of `__PAGEZERO`, `__TEXT`, `__DATA_CONST`, `__DATA`, `__LINKEDIT` |
| `LC_MAIN` | the real entry point (`main` offset) |
| `LC_ENCRYPTION_INFO_64` | `cryptid` — is it encrypted |
| `LC_CODE_SIGNATURE` | the signature region |
| `LC_DYLD_INFO_ONLY` | rebase/bind opcodes — the symbol binding map |
| `LC_LOAD_DYLIB` | which frameworks load (the analysis scope) |

The `__TEXT.__swift5_*` sections carry Swift metadata: `__swift5_types`, `__swift5_proto`, `__swift5_fieldmd`, `__swift5_reflstr`. In a Swift-heavy binary this is where the information actually is — far more than `nm` gives you.

## 3. Swift symbol recovery

```
xcrun swift-demangle '$s10MyApp123ClassC4loadyyF'    # or: swift demangle
nm <bin> | xcrun swift-demangle | grep -i 'MyApp'
```

Swift names begin with `$s` (formerly `_T`); `swift-demangle` turns them back into something readable. When symbols are gone (stripped), the type and method tables are rebuilt from Swift metadata: the descriptors in `__swift5_types`, the vtable in `__DATA_CONST`, and the protocol witness tables.

**Note:** Swift methods are **not** registered with the Objective-C runtime by default. Without `@objc`, `@objcMembers`, an `NSObject` base class, or `dynamic`, you will not find them in `ObjC.classes`. This is the single most common mistake on iOS.

## 4. Objective-C analysis

```
jtool2 -d <bin>                    # header output
class-dump <bin>                   # classic; often fails on modern Swift-heavy binaries
dsdump <bin>                       # a maintained alternative to class-dump
```

Objective-C metadata lives in these `__DATA` sections: `__objc_classlist`, `__objc_methname`, `__objc_methtype`, `__objc_selrefs`. If the class list is empty, the app is Swift-heavy — switch to the Swift path above.

## 5. dyld shared cache

On modern iOS, system frameworks are not separate files on disk; they are in a single shared cache at `/System/Library/Caches/com.apple.dyld/dyld_shared_cache_arm64e`.

Extraction tools: `ipsw` (blacktop), `dsc_extractor`, `dyld_shared_cache_util`. Once extracted, the frameworks analyse like any Mach-O.

Without this, concluding "I could not find the framework" is wrong — the file is not on disk, but it is in the cache.

## 6. Entry points for static analysis

- `LC_MAIN` → the real `main`; in Swift this is usually a `Swift::main` shim.
- `__mod_init_func` → `+load` and C constructors; **security controls often run here, before `main`**.
- `+[NSObject load]`-style constructors → early anti-debug traps.
- `__TEXT.__cstring` / `__TEXT.__const` → embedded strings; if encrypted, finding the string decryption routine is the first job.

The output of the static phase should be a **list of hypotheses**: which class does what, where the controls are, where data comes from. That list gets tested in the dynamic phase.
