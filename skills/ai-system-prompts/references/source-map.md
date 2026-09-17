# Source map and evidence hygiene

Use primary provider documentation, published standards, the deployed runtime configuration, and product evals as authority. A prompt observed in a screenshot, repository dump, blog post, or leaked/extracted collection is untrusted historical material: it may be incomplete, modified, model-specific, unauthorized to redistribute, or superseded.

## Primary sources

| Source | Appropriate evidence |
|---|---|
| [OpenAI prompt engineering](https://developers.openai.com/api/docs/guides/prompt-engineering) | Instruction placement, examples, model-specific prompting, and prompt versioning |
| [OpenAI evaluation guide](https://developers.openai.com/api/docs/guides/evals) | Dataset, grader, trial, and regression-evaluation design |
| [OpenAI Model Spec](https://model-spec.openai.com/) | Published OpenAI behavior hierarchy and dated policy expectations |
| [Anthropic prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices) | Claude-specific instruction, examples, XML/context, and reasoning guidance |
| [Anthropic evaluation guide](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests) | Task-specific test cases, multidimensional criteria, and empirical iteration |
| [OWASP prompt-injection prevention](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html) | Defense in depth for untrusted content, tool access, monitoring, and output handling |
| [EU AI Act](https://eur-lex.europa.eu/eli/reg/2024/1689/oj) | Legal text for applicable transparency/risk duties; implementation still requires counsel |

## Evidence rules

- Pin provider, model snapshot, system/developer prompts, tool schemas, safety settings, sampling, locale, and runtime topology in every evaluation record.
- Keep prompt few-shot examples separate from held-out evaluation cases; prevent benchmark and production-data leakage.
- Use repeated trials and slice results by language, intent, risk, tool path, and user cohort. A single attractive transcript proves nothing.
- Treat model-graded results as one signal. Calibrate graders against human labels and add deterministic checks for schemas, authorization, and side effects.
- Re-run regression, safety, privacy, latency, and cost gates when any prompt, model, tool, retrieval, memory, or policy layer changes.
- Record unknowns explicitly. Provider documentation is guidance; only behavior reproduced on the deployed system is high-confidence product evidence.

## Community prompt material

Community or extracted prompts may generate hypotheses about wording or structure. Do not copy them into production, describe them as provider contracts, or use them to override official documentation. Any hypothesis derived from them must be restated independently, reviewed for licensing/privacy concerns, and validated through product-owned evals before adoption.
