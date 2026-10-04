# Build Side — Designing and Hardening Controls

## Design rules

**1. The decision is server-side.** The client produces signal, the server decides. A control that says "exit if rooted" on the client has handed the decision to the client — which is to say, to the adversary.

**2. No single control.** One control can never be the gate. Three layers: integrity (signature pinning), environment (attestation), runtime (hook/debugger). Each closes a different attack class; none is sufficient alone.

**3. Error messages are roadmaps.** Showing the client which control failed tells the adversary where to patch. Generic behaviour on the client, detail in server logs.

**4. Controls are distributed and repeated.** One check in `onCreate` is one patch point. Spread checks over time (launch, sign-in, before payment), across surfaces (Java/Kotlin, native, network layer), and report results over independent paths.

**5. Controls verify each other.** If two controls check each other's result, disabling one triggers the other. Example: a second control that measures the execution time of the integrity check.

**6. Critical controls live natively.** The Java/Kotlin layer is the easiest to hook. Write critical comparisons in C/C++, strip symbols, and leave no meaningful names at the JNI boundary.

## Obfuscation

- **String encryption is mandatory.** An adversary who can read `"rooted"`, `"frida"`, `"tamper"` with `strings` maps your entire control surface in ten minutes.
- **Control flow flattening** — OLLVM-style passes. Costly; measure it, every pass adds CPU and size.
- **Class and method names** must be meaningless; do not ship `RootDetectionHelper.checkRoot()`.
- **Log hygiene** — no log line that leaks control internals may survive the release build.
- **R8/ProGuard alone is not enough**; it deletes names, it does not hide behaviour. Behavioural hiding needs string encryption and moving logic into native code.

## False positive management

This matters as much as the control itself and is the most commonly skipped part.

1. **Telemetry before enforcement.** Ship a new control reporting-only first. Measure which devices trip it.
2. **Staged rollout.** 1% → 10% → 50% → 100%. Read the false positive rate at each step.
3. **A known-clean population.** Corporate MDM devices, users of accessibility services, developer devices, debug builds — define a separate path for these.
4. **The cost of a false positive.** In a banking app, a root detection false positive means the user cannot open the app — contact centre load plus app uninstalls. Weigh that against the number of adversaries the control actually stops.

## Attestation integration

**Play Integrity (Android)** — server-side verification is mandatory. Choose between a standard request (low latency, frequent) and a classic request (more signal, slower). Know the difference between `MEETS_DEVICE_INTEGRITY` and `MEETS_STRONG_INTEGRITY`: the strong level requires hardware-backed proof and fails on older devices.

**App Attest (iOS)** — `generateKey` once on the device, `attestKey` once to the server, then `generateAssertion` on every subsequent request. Verify the assertion **on every request** server-side. The client saying "I attested" is not evidence; the evidence is the signature verification on the server.

**Android Key Attestation** — parse the certificate chain produced with `setAttestationChallenge` on the server; the chain carries the device's boot state and verified environment. Verifying certificate extensions is a different operation from reading a boolean sent by the client.

## Performance budget

- Controls must not block the main thread. A 200 ms hash on launch is a slowdown the user feels.
- Compute integrity hashes incrementally or cache them; hashing a whole segment on every launch is unnecessary.
- Tie check frequency to the risk moment: full checks before sign-in and money movement, light checks during navigation.

## Break your own control

Before shipping, try to break your own control. What you are measuring is how long it takes an adversary to notice it and how long to bypass it. If you do not know those two numbers, you do not know the control's value.

Acceptance criteria: that the control **fires**, that its **result reaches the server**, and that the **server's decision changes** must each be proven separately. If any of the three is missing, the control does not exist.

## Realistic expectations

RASP stops script kiddies and automated tooling. It does not stop a targeted adversary — it extends their timeline and leaves traces. Saying "bypass cost is this, detection signal is this" is correct; saying "unbypassable" is not. False confidence is a bigger risk than the control is an asset.
