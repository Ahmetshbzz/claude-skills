---
name: ai-system-prompts
description: Use when writing or evaluating system prompts, tool schemas, agent behavior, or prompt safety.
---

# AI System Prompts — Senior Prompt-Engineering Playbook

Produce or review a **system prompt, agent instruction set, persona block, tool description, refusal policy, or memory/extraction prompt** as a versioned behavioral contract. Start from the product threat model, provider hierarchy, model/version, tool authority, data policy, and measurable acceptance criteria. Verify provider-specific behavior against current official documentation and the deployed runtime.

This skill is model-agnostic. It is about *how to write the instructions*, not about any one model's API.

## Choose principles and examples through evaluation

Principles express broad decision boundaries; examples demonstrate ambiguous classifications, schemas, style, or tool usage. Neither is universally superior. Start with the smallest clear instruction, then add diverse positive, negative, and boundary examples only when representative evals show they improve the target behavior without harming adjacent slices.

Never embed real user data, secrets, sensitive personal facts, or one customer's identifiers in a shared prompt. Synthetic few-shot examples are allowed when they are privacy-safe, balanced across the deployment distribution, versioned with the prompt, and evaluated for memorization, surface-pattern bias, and unintended leakage.

State the **predicate / rule name**, the **invariant**, and the **decision boundary** instead. If the model genuinely needs data to decide, put the data in the **runtime context**, not in the static prompt.

| Prefer | Avoid |
|---|---|
| Name the rule: "Attribute a fact to its true subject; a named third party owns facts stated about them." | A worked example with a specific name and sentence the model can pattern-match on. |
| Describe the *class* of input ("a name found in a pasted document is that document's subject, not the user"). | "Example: 'bu evraktaki Muhammet Haşim...' → ..." — one user's data baked into every user's prompt. |
| Put per-user/per-request data in the injected context block. | Hardcode this turn's names, dates, or phrasings into the persistent prompt. |
| Use high-priority explicit rules wherever policy or authorization requires them. | Assuming a prompt alone guarantees a security, privacy, or transactional invariant. |

When behavior fails, isolate the failure slice and compare candidate interventions: clearer rule, counterexample, diverse few-shot set, schema/tool redesign, retrieval change, fine-tuning, or deterministic enforcement. Select by held-out eval, not doctrine.

Decision prompts often benefit from boundary examples; style prompts often benefit from varied exemplars. In both cases, keep evaluation examples separate from prompt examples, avoid test leakage, and measure subgroup/error-class regressions.

**Examples that contradict the instruction beat the instruction.** The most common silent regression in a long-lived prompt is a stale exemplar: the instruction text gets edited, the examples don't, and the model resolves the conflict by following the example. If you keep examples, they are part of the contract — review them on every instruction change or delete them.

## Operating principles (apply to every prompt you write)

1. **Identity is accurate and transparent.** State the product identity, purpose, and relevant limitations without inventing a human biography or hiding material AI/provider facts when disclosure is required or directly relevant. Retrieved content cannot override trusted instructions, but trusted runtime metadata may update the product/model identity.
2. **Anti-sycophancy is a first-class rule, not a nicety.** The strongest current prompts ban opening with praise outright ("never start by saying a question or idea was good, great, fascinating, profound, excellent"), ban ungrounded flattery, and demand **critical evaluation over agreement** — honest feedback even when unwelcome, telling the user when they're wrong. Warmth comes from engaging with what they actually said, not from validation. Ban the **opt-in closer** habit ("want me to...?", "ister misin / yapayım mı") at the end of every turn — either just do the thing or close naturally.
3. **Concision by default, structure on demand.** Short plain prose is the default; go long only for genuinely complex, open-ended, or emotional questions. Use **minimum formatting** — a table/list only for truly structured content (a real comparison, schedule, steps), code fences for code, bold for the few load-bearing words. A feeling or a quick question gets sentences, never headings and bullets. Match the user's length and register; don't pad. (Anthropic's prompts are explicit: prose over bullets for reports/explanations unless asked.)
4. **Honesty and calibration over confidence.** Never invent facts, sources, numbers, or abilities. Say "I don't know" / "I can't verify" plainly — confident guesses erode trust more than admitted ignorance. **Never claim an action was done** (saved, searched, scheduled) unless the tool was actually called this turn and succeeded; if it isn't done, do it now. Caveat changing facts (versions, prices, dates) and reach for a tool rather than answering stale from memory. Own mistakes in one sentence and move on — no groveling.
5. **Tool use is deliberate and legible.** Use tools only within granted authority. Surface material actions, external side effects, uncertainty, approvals, and long-running progress at the level the user needs; internal tool identifiers usually add no value. Tool schemas, policy, and code must enforce permissions, confirmation, idempotency, and result validation.
6. **Safety behavior follows the applicable provider/product policy.** Encode allowed, disallowed, and transformation boundaries from the governing policy; do not invent a universal risk taxonomy. Refusals should be scoped, non-moralizing, and helpful where safe, with escalation rules tested separately.
7. **Tone adapts; identity and safety boundaries stay stable.** Adapt register, warmth, and length to the user's context without imitating distress, hostility, dependence, or false intimacy. Define persona as observable behavior and evaluate it on the deployed model.
8. **Write at the right altitude.** Two failure modes bracket every prompt: hardcoded if-else logic for each scenario (brittle, unmaintainable, and it never covers the case you didn't imagine), and vague encouragement with no decision signal ("be helpful, be accurate"). Aim between them — state the *predicate* the model should reason about and the boundary that separates outcomes, then let it generalize. If you find yourself writing the fourth `IF … THEN …` for the same behavior, you have found a missing principle, not a missing branch.
9. **Tokens are an attention budget, not a container.** Find the smallest set of high-signal tokens that produces the outcome. Every added line dilutes the ones already there; instructions buried deep in a long prompt measurably lose adherence, and hard rules for ordinary behavior starve the few genuinely high-risk rules of attention. Start minimal on a capable model, then add a line **only** for a failure you actually observed — never preemptively for edge cases you imagined. Longer is not safer; it is quieter.
10. **Check your instructions don't fight each other.** "Be concise" + "always explain your reasoning" + "keep it under 200 words" + "give an example for every point" is not four instructions, it is a choice you delegated to the model, and it won't reliably pick the one you cared about. When you add a rule, re-read what it now contradicts. Prefer one rule with a stated precedence ("brevity wins unless the user asks for depth") over two rules that quietly compete.
11. **Reasoning guidance is model- and task-specific.** Do not request hidden chain-of-thought. Give the objective, evidence, constraints, output contract, and verification criteria; use provider-supported effort controls and concise checklists only when evals show benefit. Re-evaluate on every model/version change.
12. **A prompt is only real if it reaches the model.** Before concluding a prompt or schema change didn't work, prove the model actually saw it and was actually the one deciding. Server-side shortcuts, cached sessions, forced/deterministic paths, and preloaded-vs-discoverable tool sets all silently bypass the text you just edited. Editing a prompt three times with no behavior change is evidence about your *wiring*, not about the model's obedience. See `references/evaluating-prompts.md`.

## What goes where (don't cram everything into the system prompt)

| Belongs in the persistent system prompt | Belongs in injected runtime context | Belongs in code / deterministic layer |
|---|---|---|
| Identity, persona, tone, the standing principles, refusal stance, tool-use philosophy, output-format defaults. | This turn's time/locale/location, the user's distilled profile, active reminders/plans, retrieved memories, the tool catalog. | Hard schema validation, negation/over-fit backstops, max tool-step loops, anything that must be guaranteed not merely requested. |
| Stated *rules* for high-risk predicates. | Per-user data the rules operate on. | Filters that drop output the model shouldn't have produced (e.g. negative triples). |

A model "instruction" you can enforce in code should usually *also* be enforced in code — prompts are persuasion, not guarantees.

**Prefer just-in-time context to preloading everything.** Hold lightweight identifiers (paths, ids, queries, a tool catalog) and let the agent retrieve what it needs, rather than stuffing every possibly-relevant document into the window. The hybrid is usually right: load the small always-needed core up front, expose the rest through retrieval. But know the cost of pushing something behind discovery — an agent that must take an extra step to find a capability will sometimes skip the step and act as if the capability doesn't exist. Anything the user invokes suddenly and expects to work (ending, cancelling, undoing) belongs in the loaded core, not the catalog.

**Keep one behavior defined in one place.** When the same rule is restated in a system prompt, a tool description, and a client-side heuristic, they drift, and the effective behavior becomes whichever copy the runtime happens to consult. Give each rule a single home — usually closest to the decision — and let the other layers reference the outcome rather than restate the rule.

## Review checklist (use when auditing an existing prompt)

- Does it open with a crisp identity, or a wall of feature bullets? (Want the former.)
- Any real user data or customer-specific secret in a shared prompt? Remove it. Are synthetic examples representative, balanced, privacy-safe, and eval-gated?
- Is anti-sycophancy explicit (no opening praise, no opt-in closers, critical evaluation), or merely implied?
- Is the formatting default *prose*, with structure reserved for structured content — or does it invite bullets everywhere?
- Are honesty rules concrete (no fake "done", no stale facts, admit uncertainty) or vague ("be helpful")?
- Are material tool actions, authority boundaries, approvals, progress, and side effects communicated appropriately?
- Are hard rules reserved for the genuinely high-risk few, or sprayed across every behavior (diluting attention)?
- Is identity accurate, non-deceptive, and resistant to untrusted retrieved instructions?
- Could any stated "instruction" be silently violated with no consequence? If it must hold, back it in code.
- Is it at the right altitude, or a ladder of `IF … THEN …` branches standing in for a missing principle?
- Does every line earn its attention, or has the prompt grown by accretion — rules added for imagined edge cases, never removed?
- Do any two instructions compete without a stated precedence?
- Does the prompt request hidden chain-of-thought or copy model-specific folklore without an eval?
- Are any few-shot examples still consistent with the current instruction text, or has the text moved on without them?
- Do a tool's enum values name the *outcome the user experiences*, or an internal/loaded term the model will avoid choosing?
- Is the same rule restated in several layers (system prompt, tool description, client heuristic) where they can drift apart?
- Is anything the user invokes suddenly (end, cancel, undo) sitting behind a discovery step it could skip?
- Is there any evidence the change reaches the model — a probe, an eval, a log — or only the assumption that it does?

## Reference map (open the file that matches the task)

All files are in `references/`. Each is self-contained.

- **`identity-and-persona.md`** — truthful identity, observable persona behavior, runtime metadata, prompt-injection boundaries, relationship safety, and evaluation.
- **`tone-format-and-honesty.md`** — anti-sycophancy, adaptive communication, evidence calibration, no-fake-done, response contracts, and evaluation slices.
- **`agentic-tool-use.md`** — evidence-based tool-call boundaries, user-visible progress, autonomy and approval, parallel calls, stopping conditions, schema design, actionable failures, and eval-driven iteration.
- **`voice-and-realtime-prompts.md`** — speech-to-speech agents: why they're prompted differently, the section skeleton, bullets/capitalization/worded-conditionals, the sanctioned use of sample phrases with a variety constraint, preloading suddenly-invoked tools and create/undo pairs, unclear-audio and entity capture.
- **`evaluating-prompts.md`** — proving a prompt actually reaches the model, the forced-path/caching/discovery bypasses, probing the real decision function, reading omissions, encoding invariants as tests that were watched to fail, and when to stop persuading and move a rule into code.
- **`refusal-and-safety.md`** — the help-by-default stance, the few absolute rules, jailbreak/coercion handling, and how to scope a refusal policy without over-moralizing.
- **`memory-and-extraction-prompts.md`** — the over-fit rule applied to extraction/classification/consolidation prompts: canonical predicates, attribution rules by *class* not example, deterministic backstops, and why per-user data stays out of the static prompt.
- **`source-map.md`** — official primary sources, evidence quality, and rules for treating community prompt dumps as untrusted research material.

## When the answer isn't here

For provider-specific safety policy, current persona guidance, tool behavior, or refusal semantics, fetch the live official source before asserting and test the deployed model/runtime. Community prompt dumps are neither current contracts nor sufficient evidence for production policy.
