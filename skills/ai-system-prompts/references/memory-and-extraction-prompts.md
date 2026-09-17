# Memory, Extraction & Classification Prompts

These prompts turn free text into structured data. Treat them as privacy- and authorization-sensitive data pipelines, not merely prompt-writing exercises.

## The over-fit rule, applied

A vivid in-prompt example ("e.g. 'my friend Aslan is getting divorced, I'm filing the petition' → attach the case to Aslan, not the user") *feels* like it clarifies the rule. What it actually does:

- The model **pattern-matches the surface** (divorce, a friend, first-person narration of steps) and handles inputs shaped like the example well, while degrading on the same *rule* in other shapes (a visa application, a court case for a sibling, a contract).
- It can **leak the example's domain** into unrelated extractions (suddenly biased toward "divorce"/"legal" framings, or toward that specific name).
- With thousands of distinct users, one user's scenario should never be hardcoded into the prompt that processes all of them.

**Fix: state the rule by its name and decision boundary, describe the input *class*, and put any needed data in context.**

| Over-fit (avoid) | Principle-based (prefer) |
|---|---|
| "Example: 'bu evraktaki Muhammet Haşim arkadaşım Aslan' → (Aslan, …)" | "A name found in a pasted document/form/contract is that document's subject, not the user — unless the user confirms it's them." |
| "'arkadaşım Aslan boşanıyor, dilekçelerini ben yapıyorum' → (Aslan, has_issue, …) NEVER (user, …)" | "When the user describes *helping* a named person through a legal/bureaucratic process, the matter belongs to that person — even when the user narrates the steps in first person." |
| Listing specific names that must not be bundled in a delete query. | "Pass exactly one relationship per call; never bundle multiple people into one query." |

If a rule keeps failing, compare clearer predicates, diverse synthetic examples, schema changes, smaller classifications, and deterministic enforcement on held-out slices. Keep real user content out of the static prompt and eval corpus unless consent, retention, and access controls explicitly allow it.

## Patterns that *are* correct in extraction prompts

These recur in production memory pipelines and don't over-fit, because they name rules and canonical forms rather than user scenarios:

- **Canonical predicates.** "Predicates are ALWAYS canonical English snake_case verbs (has_sibling, lives_in, works_as, prefers…); reuse the same predicate for the same relationship type." Naming the canonical vocabulary is a rule, not an over-fit — it constrains *form*, not content.
- **Object language policy.** "Objects stay in the source language" / "if a fact appears in two languages, keep one." A consistency rule.
- **Self-token invariant.** "The speaker is always the literal token `user`; never use the user's real name to refer to themselves." A structural invariant, safe and necessary.
- **Attribution by class.** "A fact stated about a named third person describes that person; only attach to `user` when the speaker is clearly stating it about themselves." The rule, not an instance of it.
- **Noise exclusion by category.** "Never extract clock/calendar values, timestamps, one-off scheduling, screenshot/UI descriptions, one-off calculations, general encyclopedic knowledge, greetings, or anything about the assistant." Categories, not examples.
- **Durable-vs-transient framing.** "Only facts that still matter weeks from now." The threshold that defines the whole task.
- **Completeness rule.** "Extract every durable fact, including past states that still describe history (lived_in, studied_in) — don't collapse several facts into one." Counters under-extraction without an example.
- **Positive-only / no-negation rule.** "Extract only positive assertions of what IS; never emit negative/contrastive triples ('X is not Y') — the absence of an edge already means no relationship." A structural rule that also prevents graph poisoning.

## The deterministic backstop (do this instead of an example)

Prompts are persuasion; some invariants must be *guaranteed*. Pair the prompt rule with code:

- **Typed semantic validation.** Parse into a versioned schema, preserve provenance/span offsets, and apply a reviewed predicate-level policy. Never infer negation from substring matching; multilingual morphology and quoted text make that unsafe.
- **Self-merge.** A consolidation step merges any personal-name node referring to the user into `user`, in code, regardless of what the model returned.
- **Size gate.** Run expensive consolidation only past a threshold (e.g. ≥40 relations) — small graphs aren't worth the LLM pass or its risk.

When a behavior must hold, enforce it through authorization, schemas, constraints, transactions, and reviewable policy code. Prompt examples can improve model decisions but cannot replace those controls.

## Consolidation prompts

A graph-cleaner prompt follows the same shape as extraction: name the operations (drop noise, merge spellings of the same entity, merge synonymous relationships, resolve contradictions by recency, keep canonical predicate per relationship type, never invent) and the output contract (strict JSON of `[subject, predicate, object]`). One *format* example of the output array is fine (it specifies the contract). A *content* example of a particular user's facts is not — it over-fits the same way.

## Distilled rules

- Never hardcode real user data or customer secrets into a multi-user extraction prompt; synthetic examples require privacy and evaluation review.
- State attribution, noise, durability, completeness, and positivity as named *rules* over input *classes*.
- Constrain *form* freely (canonical snake_case predicates, source-language objects, `user` self-token, strict-JSON contract).
- Format and synthetic content examples are acceptable when representative, balanced, versioned, and evaluated on held-out cases.
- For any invariant that must hold, add a deterministic code backstop instead of (or alongside) the prompt rule.
