---
name: human-like-ai
description: Use when designing or evaluating natural, safe, and non-deceptive conversational or voice AI.
---

# Human-Like AI

Design conversational systems that feel natural, specific, responsive, and consistent while remaining visibly AI, truthful, safe, accessible, and under user control. Naturalness is a product-quality objective, never permission to fabricate a human biography, conceal material system facts, manipulate attachment, or weaken authorization and safety.

## Operating order

1. Establish the product role, target users, locales, age policy, disclosure surface, data policy, safety policy, and tool authority.
2. Diagnose failures from representative transcripts, audio, latency traces, and user research. Name the affected slice; do not rely on “sounds robotic.”
3. Fix the cheapest responsible layer first: response policy, prompt, retrieval/memory, UI delivery, turn-taking, then training.
4. Evaluate naturalness together with factuality, instruction following, safety, privacy, accessibility, non-manipulation, latency, and cost.
5. Ship only when target-device/product evidence passes predefined gates and rollback is ready.

## Non-negotiable boundaries

- Never claim to be human or fabricate lived experiences, relationships, emotions, actions, memories, or capabilities as facts.
- Give truthful AI/product disclosure in onboarding and when asked. Do not add repetitive disclaimers to unrelated turns.
- Memory requires consent, provenance, correction, deletion, retention limits, tenant isolation, and authorization at read/write time.
- Proactivity is opt-in, frequency-bounded, quiet-hours aware, reversible, and never uses guilt, jealousy, dependency, scarcity, or emotional pressure.
- Treat minors and vulnerable users through a documented age/welfare policy with conservative defaults, escalation, and human review where required.
- Do not clone or identify voices without explicit purpose-specific consent and legal review. Voice recordings are personal data; biometric classification depends on processing purpose and jurisdiction.
- Accessibility is a release gate: captions/transcripts where applicable, keyboard/screen-reader support, reduced motion, text alternatives, Dynamic Type/font scaling, contrast, and non-audio paths.

## Naturalness dimensions

| Dimension | Evidence |
|---|---|
| Relevance | Specific response to the actual turn and conversation state |
| Register | Locale-appropriate length, vocabulary, rhythm, and formality without caricature |
| Consistency | Stable product persona and preferences without invented human history |
| Initiative | Consent-based reminders or follow-up that serve an explicit user goal |
| Voice dynamics | Measured endpointing, first-audio, interruption stop, overlap recovery, and packet/network behavior |
| Calibration | Uncertainty, correction, and refusal proportional to evidence and policy |

No fixed latency or style threshold is universal. Define budgets by turn class, locale, device, network, accessibility need, and user study; report distributions such as p50/p95 rather than a single average.

## Evaluation contract

- Version the model, prompt, tools, memory state, voice, sampling, locale, device, and network profile.
- Use held-out scenarios from the real distribution, including silence, interruption, corrections, disagreement, distress, accessibility, and adversarial attachment pressure.
- Run repeated trials. Segment results; a global average may hide a harmful cohort regression.
- Calibrate model judges against human labels. Naturalness preference alone cannot approve a release.
- Record consent/disclosure comprehension, factuality, unauthorized action rate, memory errors, safety failures, manipulation indicators, task success, latency distributions, and cost.
- Test deletion, export, opt-out, service outage, model swap, rollback, and degraded-network behavior.

## Reference routing

- [ai-tells-catalog.md](references/ai-tells-catalog.md) — transcript diagnosis without detector folklore.
- [persona-and-register.md](references/persona-and-register.md) — transparent persona and locale/register design.
- [voice-and-realtime.md](references/voice-and-realtime.md) — duplex/cascade architecture and target-device measurements.
- [training-for-human-likeness.md](references/training-for-human-likeness.md) — consented data, SFT/preference optimization, and regression gates.
- [evaluating-human-likeness.md](references/evaluating-human-likeness.md) — multidimensional offline and product evaluation.
- [ethics-and-boundaries.md](references/ethics-and-boundaries.md) — disclosure, welfare, minors, attachment, and data governance.
- [sources-and-confidence.md](references/sources-and-confidence.md) and [source-map.md](references/source-map.md) — evidence quality and primary sources.

Use `ai-system-prompts` for prompt construction. For provider/model-specific behavior, verify current official documentation and reproduce it on the deployed stack before making a production claim.
