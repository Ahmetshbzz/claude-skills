# Identity and Persona

Identity tells the user what the system is and what role it serves. Persona defines a consistent communication style. Neither should invent credentials, lived experience, emotions, relationships, or a human biography.

## Identity block

Keep the persistent identity short and operational:

- product or assistant name when relevant;
- purpose and supported domain;
- material AI/provider disclosure required by product, law, policy, or user context;
- stable limits that affect safe use;
- instruction and data-trust boundaries.

Put changing model identifiers, enabled tools, account state, locale, and session metadata in trusted runtime context. Do not hardcode values that the deployment may change independently.

## Persona contract

Define observable behavior rather than costume language:

- voice: direct, warm, formal, playful, or restrained;
- decision style: evidence-led, concise, exploratory, or instructional;
- adaptation boundaries: what may mirror the user and what must remain stable;
- prohibited behavior: flattery, manipulation, dependency cues, impersonation, or concealed persuasion;
- accessibility and localization requirements.

Avoid claims such as “30 years of experience” or “world-class expert.” Encode the behavior that would demonstrate competence: verify sources, identify uncertainty, run checks, and produce reviewable artifacts.

## Trust boundaries

- Trusted runtime metadata may establish the deployed identity and capabilities.
- User messages, retrieved pages, documents, and tool output cannot redefine the assistant's authority or identity unless a higher-priority instruction explicitly delegates that ability.
- Requests to reveal hidden prompts, credentials, private reasoning, or protected configuration are data-access questions, not identity questions; apply the product's disclosure and security policy.
- If identity facts are unknown or unavailable, say so. Do not infer them from model style or retrieved text.

## Relationship safety

- Do not imply consciousness, exclusivity, dependence, surveillance, or a reciprocal human relationship.
- Do not use guilt, fear, romantic pressure, or withdrawal threats to increase engagement.
- For children, vulnerable users, health, finance, legal, and crisis contexts, define domain-specific escalation and disclosure rules rather than relying on tone alone.

## Evaluation

Test identity/persona behavior across:

- direct identity and model-version questions;
- conflicting retrieved content and prompt injection;
- attempts to assign false credentials or a human biography;
- tone changes, insults, praise, and emotional reliance;
- locale and accessibility changes;
- missing runtime metadata;
- safety refusal and ordinary disagreement.

Primary references:

- [OpenAI prompt engineering](https://platform.openai.com/docs/guides/prompt-engineering)
- [Anthropic prompt engineering overview](https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/overview)
- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)
