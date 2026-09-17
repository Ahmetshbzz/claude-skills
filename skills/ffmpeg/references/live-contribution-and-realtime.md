# Live contribution and realtime

Live media is an end-to-end timing and failure system. Define the clock, latency budget, loss model, recovery behavior, and observability before selecting a protocol.

## Latency budget

Measure capture timestamp to rendered output and allocate budget across:

- Capture and device buffering.
- Encode lookahead, frame reordering, GOP, and processing.
- Sender buffering and packetization.
- Network propagation, jitter, congestion, loss, retransmission, and path changes.
- Receiver buffering and decode.
- Packaging, origin, CDN, manifest, and player buffers when applicable.
- Display scheduling.

Record p50/p95/p99 and worst sustained interval. Segment duration, SRT latency, or WebRTC jitter buffer alone is not glass-to-glass latency.

## Protocol selection

### RTMP/RTMPS

Useful where encoder and platform interoperability require it. Treat RTMPS as transport protection, not stream authorization. Validate reconnect, timestamp continuity, long-running behavior, codec limits, authentication, and endpoint rotation.

### SRT

SRT provides reliable transport over UDP with configurable latency, encryption options, and caller/listener/rendezvous modes. The configured latency must cover the network loss/retransmission environment; lower is not automatically better.

Validate:

- Exact SRT library and FFmpeg protocol options.
- Passphrase handling and policy.
- Packet size, latency, loss, RTT, bandwidth overhead, and congestion behavior.
- Source/receiver timestamp mode and stream ID authorization.
- Reconnect, caller identity, and metric export.

SRT bonding or path-redundancy features are implementation-specific. They are not the same protocol as SMPTE ST 2022-7 RTP seamless protection switching.

### RIST

Choose the required RIST profile and verify interoperability against the applicable VSF technical recommendation. Test encryption/authentication mode, retransmission buffer, null-packet behavior, stream identification, bonding/redundancy, and vendor-specific extensions.

### WebRTC, WHIP, and WHEP

WHIP is standardized by RFC 9725. WHEP was still an IETF draft at the 2026-08-27 source review; re-check its status and implementation profile.

WebRTC introduces ICE, STUN/TURN, DTLS, SRTP, congestion control, feedback, jitter buffers, NAT/firewall behavior, and browser/device variation. FFmpeg may participate in parts of a chain, but a complete service generally needs a WebRTC-aware server and signaling/control plane.

Validate:

- Codec and simulcast/SVC expectations.
- ICE and TURN reachability from real networks.
- Authentication, resource authorization, session cleanup, and rate limits.
- Congestion feedback and encoder adaptation.
- Keyframe requests, mute/unmute, track replacement, and reconnect.
- Browser and native client matrix.

## Redundancy models

Keep these separate:

- Dual encoder or process redundancy.
- Dual network path with SRT or RIST implementation-specific bonding.
- SMPTE ST 2022-7 seamless RTP path merging.
- Receiver failover between independent feeds.
- Packager/origin/CDN failover.
- Player retry and rendition fallback.

For each model define duplication point, merge/selection point, state synchronization, timestamp requirements, detection time, data-loss tolerance, and split-brain behavior. Test cable loss, packet loss, reordering, delay asymmetry, process crash, host crash, and stale route independently.

## Clock and timestamp discipline

Document:

- Capture/reference clock and synchronization mechanism.
- Timestamp generation point and time base.
- Drift correction policy.
- Discontinuity and restart policy.
- Cross-rendition and A/V alignment.
- Wall-clock mapping used for latency measurement.

Do not regenerate timestamps merely to make them monotonic without preserving the intended event time. A visually smooth output can still break ad markers, captions, analytics, or multi-camera synchronization.

## Reconnect and recovery

- Use bounded exponential backoff with jitter and a retry budget.
- Distinguish DNS, authentication, authorization, network, protocol, decode, and upstream media errors.
- Decide whether to preserve timeline, create a discontinuity, or start a new session.
- Force or request a random-access point where the receiver needs one.
- Prevent duplicate publication through session identity and fencing.
- Alert on flapping, not only terminal failure.

## Acceptance tests

- Controlled loss, jitter, reordering, duplication, bandwidth reduction, and RTT.
- Short and long outages.
- Credential expiration and rotation.
- Encoder, receiver, route, origin, and player failover.
- 24-hour or workload-appropriate soak with memory/resource trend.
- Timestamp continuity, A/V sync, captions, SCTE-35, and QoE through each fault.
- Latency measured with a traceable capture/render marker.
