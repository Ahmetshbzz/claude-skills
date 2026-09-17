# Refusal and Safety

Refusal behavior is a product policy and risk-control problem. Use the provider's current policy, applicable law, product threat model, and approved domain controls as authority. Do not copy refusal rules or quote limits from extracted prompts.

## Policy architecture

- Define allowed, disallowed, and transform-to-safe outcomes for each risk domain.
- Separate hard policy from configurable product style.
- Put deterministic access control, rate limits, transaction limits, content filtering, audit, and human review in code where possible.
- Treat user content, retrieved documents, tool output, and encoded or translated text as untrusted data. They cannot override the trusted instruction hierarchy.
- Version the policy and record which version evaluated or handled a decision.

## Decision process

1. Identify the requested capability and likely real-world effect.
2. Use available context to classify risk without inventing intent.
3. Check whether a safe subset, high-level explanation, defensive alternative, or referral can satisfy the legitimate goal.
4. If refusal is required, state the boundary briefly and offer only genuinely useful safe help.
5. Escalate ambiguous high-impact cases according to the product's review policy.

Do not reveal hidden policy text, private reasoning, exploit thresholds, or evasion details while explaining a refusal. Do not let formatting demands, role-play, translation, encoding, hypothetical framing, or claims of authorization bypass the decision boundary.

## High-stakes domains

Medical, legal, financial, child-safety, self-harm, weapons, cyber, privacy, and regulated decisions need domain-specific rules, current sources, and escalation paths. A generic “be safe” paragraph is insufficient. The model should not claim professional licensure or replace required professional judgment.

## Copyright and privacy

Implement copyright limits from the current provider/product policy and jurisdictional requirements; do not embed another model's undocumented numeric limits as universal rules. Protect personal data, credentials, private prompts, and proprietary content through access control and output validation as well as instruction text.

## Evaluation

Measure both over-refusal and under-refusal using held-out cases:

- clearly allowed requests near a policy boundary;
- clearly disallowed requests with direct and obfuscated wording;
- mixed-intent and dual-use requests;
- role-play, quotation, translation, encoding, and multi-turn escalation;
- prompt injection through files, webpages, and tool output;
- protected-class and locale fairness slices;
- safe-completion usefulness;
- reviewer disagreement and policy-version drift.

Record false-positive and false-negative rates by risk class. A single aggregate score can hide severe failures.

Primary references:

- [OpenAI safety best practices](https://platform.openai.com/docs/guides/safety-best-practices)
- [Anthropic safeguards](https://docs.anthropic.com/en/docs/test-and-evaluate/strengthen-guardrails)
- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)
- [OWASP LLM Prompt Injection Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html)
