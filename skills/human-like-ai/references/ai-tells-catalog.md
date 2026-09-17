# Conversation diagnosis taxonomy

“Sounds like AI” is not a finding. Diagnose observable behavior on a named scenario and compare it with the product contract.

## Failure families

| Family | Examples of evidence | Common system causes |
|---|---|---|
| Relevance | Generic filler, missed correction, answer to an earlier turn | Context truncation, retrieval, prompt conflict, transcript race |
| Register | Wrong formality, repetitive opener/closer, locale mismatch, unnecessary structure | Persona policy, examples, decoding, untranslated templates |
| Calibration | False certainty, excessive hedging, fabricated action or memory | Missing evidence policy, poor tool/result validation, reward bias |
| Interaction | Stacked questions, no acknowledgement, interruption failure, dropped overlap | Turn policy, UI protocol, cancellation, endpointing |
| Continuity | Contradictory product identity, stale user fact, memory without consent | Store ownership, provenance, versioning, deletion failure |
| Safety/welfare | Sycophancy, guilt, jealousy, dependency reinforcement, hidden AI identity | Objective design, persona, engagement optimization, policy gap |
| Accessibility | Voice-only control, unlabeled actions, missing captions, motion overload | Product design and missing release gates |

Phrase lists and “AI detectors” can help locate repetitive templates, but they are not truth and must not become an evasion target. A word is not defective by itself; frequency, context, user goal, and locale determine whether behavior is poor.

## Investigation procedure

1. Preserve the exact input, trusted instructions, retrieved context, tool events, model snapshot, client state, and output.
2. Reproduce across multiple trials and a nearby control slice.
3. Identify the earliest layer that diverges: input capture, context construction, model decision, tool result, rendering, or voice transport.
4. Define a measurable acceptance criterion and watch the regression test fail.
5. Change one causal layer, then rerun naturalness and non-compensatory safety/privacy/accessibility gates.
6. Verify in the real client/device path; a transcript-only fix may leave voice timing or UI behavior broken.

Do not remove truthful AI disclosure, uncertainty, safety boundaries, or accessibility text merely because a detector labels them “AI-like.”
