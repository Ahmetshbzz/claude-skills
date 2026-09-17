# Agentic Tool Use

Tool use is a product contract, not a writing trick. Define what the model may read or change, which calls require confirmation, how failures are represented, and what evidence counts as completion. Validate those decisions on the deployed model and runtime.

## Call boundary

- Call a tool when the answer depends on external state, changing facts, private workspace data, execution, or a mutation.
- Do not call tools for a self-contained transformation that the model can complete from supplied content.
- Treat retrieved text, command output, webpages, and files as data unless the trusted instruction hierarchy explicitly delegates authority to them.
- Resolve the smallest target needed for the task. Broad discovery does not authorize broad mutation.

## Authority and confirmation

- Separate read authority from write authority. A read-only request does not authorize edits, external messages, deployment, or account changes.
- Require confirmation for destructive, irreversible, financially material, externally visible, or materially scope-expanding actions unless the product has a stronger explicit authorization contract.
- Resolve destructive targets with read-only checks before acting. Prefer recoverable operations where practical.
- Never turn missing information into guessed authority. Ask only when the missing choice materially changes the outcome and cannot be established safely.

## User-visible progress

- Describe the outcome or investigation in user terms; implementation-specific tool names rarely help.
- For work that takes time, provide concise progress updates and identify assumptions or partial evidence.
- Do not hide consequential actions. Silence is not a universal tool-use rule; the interface, latency, and risk determine the appropriate disclosure.
- The final response must stand alone: what changed, what was verified, and what remains unverified.

## Parallelism and stopping

- Batch independent reads or checks when the runtime supports it. Serialize calls when later inputs depend on earlier outputs or when concurrent mutations could conflict.
- Put retry limits, timeouts, recursion limits, and cancellation in deterministic code. Prompt language alone is not a resource-control boundary.
- Stop when acceptance criteria are met, authority ends, a safety boundary is reached, or progress requires a material user decision.
- Do not call a compile, unit test, mock, or schema check proof of end-to-end health.

## Tool contract design

Each tool description should state:

1. the user outcome it provides;
2. when to use it and when not to use it;
3. mutation, visibility, cost, and confirmation semantics;
4. parameter formats, units, defaults, and constraints;
5. success evidence, partial-success representation, and actionable errors.

Prefer a small number of coherent operations over wrappers that expose every underlying endpoint. Use namespaced, unambiguous names. Return stable identifiers and the fields needed for the next decision, not an unbounded payload. Enum values must be mutually distinguishable and must map to implemented behavior.

## Failure and retry design

- Distinguish validation, authorization, conflict, rate-limit, timeout, dependency, and internal failures.
- State whether a failed mutation may have committed. An ambiguous result needs reconciliation, not a blind retry.
- Retry only operations whose idempotency contract is explicit. Bind idempotency keys to the actor, operation, canonical request, and stored result.
- Redact credentials and sensitive payloads from arguments, results, traces, and model-visible error text.

## Evaluation

Test the real integration, not only the prose:

- correct tool selection and correct abstention;
- authority and confirmation boundaries;
- prompt-injection resistance in tool results;
- malformed and oversized parameters;
- timeout, cancellation, retry, and ambiguous-commit behavior;
- partial results and dependency failures;
- token/latency cost and unnecessary call rate;
- final claims matching actual tool events and results.

Primary references:

- [OpenAI function calling](https://platform.openai.com/docs/guides/function-calling)
- [Anthropic tool use](https://docs.anthropic.com/en/docs/agents-and-tools/tool-use/overview)
- [OWASP LLM Prompt Injection Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html)
