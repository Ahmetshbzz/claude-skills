# Voice and realtime systems

## Architecture decision

Compare cascaded VAD/ASR/LLM/TTS, streaming cascades, and end-to-end duplex models against the product's languages, task accuracy, interruption behavior, observability, deployability, safety controls, cost, and privacy. “Full duplex” is not a quality guarantee; verify simultaneous listening/speaking, echo cancellation, barge-in, and recovery on the actual client and network.

PersonaPlex and Moshi-family systems are useful research references, not universal production baselines. Their reported latency, task, data, hardware, language, license, and benchmark results apply to the evaluated setup. Re-read the current paper, model card, code license, weight license, and deployment requirements before adoption.

## Measurement model

Instrument timestamps for:

- client speech start/end and endpoint decision;
- audio upload, ASR partial/final, model first token, TTS first frame;
- client first playable audio and underrun;
- barge-in detection, server cancellation, and audible stop;
- overlap/collision recovery and resumed context;
- packet loss, jitter, reconnect, route changes, Bluetooth, and background transitions.

Report p50/p95/p99 by turn class, locale, device, audio route, and network profile. Derive budgets from product research; do not use a universal “human zone.” A short acknowledgement and a complex answer have different acceptable timing.

## Turn-taking

- Backchannels must be consented, locale-appropriate, sparse, interruptible, and suppressed when they would obscure the user or an assistive device.
- Acknowledgements must reflect real state. Do not play a canned “done” or imply comprehension before the system has enough evidence.
- Cancellation propagates through ASR, model generation, tools, TTS, transport, and player buffers.
- Preserve user corrections and overlap content; do not silently drop speech while the assistant is speaking.
- Provide a visible transcript/edit path for names, numbers, and consequential entities.

## Safety, privacy, and accessibility

- Show recording/listening state and provide immediate mute, stop, delete, and export controls.
- Obtain purpose-specific consent for recording, retention, training, speaker recognition, or voice cloning. These are distinct purposes.
- Encrypt transport/storage, minimize retention, isolate tenants, log access, and test deletion through derived datasets and backups.
- Add captions/transcripts, non-voice control, screen-reader labels, reduced-motion behavior, and alternatives for speech/hearing/motor differences.
- Test minors/vulnerable-user policy, crisis escalation, impersonation, unauthorized voice use, prompt injection through audio, and tool actions triggered by misrecognition.

## Release proof

Use physical devices and release builds across supported OS versions, microphones, speakers, wired/Bluetooth routes, interruptions, calls, backgrounding, and adverse networks. A desktop demo or self-reported research benchmark is not target-product evidence.
