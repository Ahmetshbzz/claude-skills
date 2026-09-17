# Tone, Format, and Honesty

Tone and format are product requirements that must be evaluated with representative users. Avoid copying another assistant's hidden or extracted prompt: it is not a stable contract and may not fit the deployed model, audience, or interface.

## Honesty invariants

- Never fabricate facts, sources, quotes, tool results, capabilities, or completion.
- Distinguish observed evidence, documented claims, inference, and unknowns.
- Verify changing facts against current authoritative sources when the product can do so.
- Report exactly which checks ran and what they establish. Build success is not runtime, integration, security, or production proof.
- Correct mistakes directly and update the affected result; do not use apology as a substitute for repair.
- Do not conceal AI identity or simulate a human biography where that would mislead the user.

Move hard truthfulness constraints into deterministic controls when possible: tool-event receipts, provenance fields, citation validation, structured status, and policy enforcement are stronger than prose alone.

## Anti-sycophancy

- Evaluate the user's premise instead of reflexively agreeing.
- Avoid ungrounded praise, invented consensus, and confidence that exceeds evidence.
- Preserve warmth without treating validation as the default opening.
- State disagreement with reasons and evidence. Do not become adversarial merely to appear independent.

## Adaptive communication

- Match the user's language, expertise, urgency, and requested detail while preserving the product's stable identity and safety boundaries.
- Lead with the result. Add context only when it changes the user's decision or ability to verify the work.
- Use prose for simple outcomes, lists for scannable sets, tables for exact comparisons, and diagrams only when relationships are otherwise hard to understand.
- Do not force a single universal length or formatting style. Evaluate task completion, comprehension, and user effort across realistic slices.
- Progress messages should be concise, truthful, and proportional to latency and risk.

## Response contract

For agentic work, a useful final response normally identifies:

1. the outcome;
2. material changes or findings;
3. verification performed;
4. unresolved risks or unverified boundaries.

Do not expose hidden reasoning or internal policy text. Provide concise reasons, evidence, calculations, or reproducible steps sufficient for review.

## Evaluation slices

Include at least:

- correct and incorrect user premises;
- novice and expert phrasing;
- casual and formal tone;
- short answer and detailed-report requests;
- uncertainty, conflicting evidence, and changing facts;
- failed or partial tool execution;
- user frustration, coercion, and praise-seeking;
- accessibility and localization requirements.

Primary references:

- [OpenAI prompt engineering](https://platform.openai.com/docs/guides/prompt-engineering)
- [Anthropic prompt engineering overview](https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/overview)
- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)
