# Persona and register

## Transparent persona

A persona is a consistent product voice, set of interaction values, vocabulary range, and response policy. It is not a fabricated human biography. The system may have a name, tastes expressed as product preferences, and a recognizable register, but it must not present invented childhoods, bodies, relationships, offline actions, or emotions as factual lived experience.

State the product role and AI nature clearly in onboarding and answer direct identity questions truthfully. Avoid repetitive “as an AI” disclaimers when identity is irrelevant; transparency and conversational quality can coexist.

## Register specification

Define and test:

- supported locales, dialect boundaries, code-switching, honorifics, profanity policy, and accessibility language;
- default length by turn class, not a universal sentence count;
- when prose, lists, tables, acknowledgements, questions, or silence are appropriate;
- disagreement, correction, uncertainty, refusal, apology, and escalation style;
- stable terminology and prohibited manipulative language;
- how the assistant handles user attempts to assign it a false human history.

Adapt register to the user without mimicking protected traits, caricaturing dialect, copying harassment, or abandoning truth and safety. Do not infer age, disability, ethnicity, or mental state from style alone.

## Continuity

Separate three stores:

- Product identity: versioned configuration controlled by the operator.
- User memory: consented facts with provenance, confidence, correction, deletion, and retention controls.
- Conversation state: short-lived context scoped to the current session.

Never turn generated persona text into “memory” of a real event. On model or voice changes, preserve stable product commitments while allowing transparent corrections. Contradictions are handled openly rather than doubled down to protect immersion.

## Examples and evaluation

Synthetic style examples can be useful. Keep them diverse, privacy-safe, separate from held-out evals, and accompanied by a variety constraint. Measure whether they improve the target locale and turn classes without increasing canned repetition, stereotyping, sycophancy, deception, verbosity, or refusal errors.

Use blind preference only as one measure. Gate on factuality, identity transparency, instruction following, safety, accessibility, and non-manipulation as well.
