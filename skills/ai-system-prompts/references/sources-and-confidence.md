# Sources and confidence

Last primary-source review: 2026-08-27. Model behavior and provider guidance change by snapshot. Pin the evaluated model/configuration and treat extracted or leaked prompts as low-confidence historical material.

## Primary sources

- [OpenAI prompt engineering](https://developers.openai.com/api/docs/guides/prompt-engineering) — current OpenAI instruction and example guidance.
- [OpenAI evals](https://developers.openai.com/api/docs/guides/evals) — evaluation design and execution.
- [OpenAI Model Spec](https://model-spec.openai.com/2025-12-18.html) — published behavior framework for that dated version.
- [Anthropic prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices) — current Claude prompting guidance.
- [Anthropic evaluation tool guide](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests) — test-case and evaluation practices.
- [OWASP LLM Prompt Injection Prevention](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html) — defense-in-depth guidance.
- [EU AI Act](https://eur-lex.europa.eu/eli/reg/2024/1689/oj) — legal text; application needs jurisdiction-specific counsel.

## Confidence

- High: behavior reproduced statistically on the pinned model, tools, system prompt, sampling, and data distribution.
- Medium: provider guidance not yet evaluated on the product's model/tool topology.
- Low: leaked prompts, single conversations, universal “reasoning model” rules, or judge-only scores.
- Reverify on every model snapshot, tool schema, provider policy, safety layer, memory design, or user-distribution change.
