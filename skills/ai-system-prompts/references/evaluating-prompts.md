# Measuring Prompts Instead of Believing Them

A prompt change is a hypothesis. The discipline that separates senior prompt work from guesswork is that the hypothesis gets tested before it is called a fix. Anthropic's tool-writing guidance makes the same point from the tooling side: evaluation is what lets you measure the impact of prompt engineering with any confidence.

## First, prove the text reaches the model

Before measuring behavior, rule out the failure that wastes the most time: the model never saw your edit, or was never the one deciding.

Things that silently bypass an edited prompt or schema:

- **A deterministic/forced path.** Routers and fast-paths sometimes synthesize the output (including tool calls and their arguments) server-side without invoking the model at all. Any value hardcoded there overrides every rule you wrote in the prompt.
- **Session or prompt caching.** A live session may hold instructions captured at connect time; a cached prefix may serve the old text.
- **Preload vs discovery.** A tool the model must discover before calling is a tool it can skip; the schema you improved may simply never be in context at decision time.
- **A second copy of the rule.** A client-side heuristic or a duplicate instruction in another layer can override the model's choice after the fact.
- **A stale deployment.** The running process, not the repository, is what answers.

The tell is diagnostic: **the same edit made three different ways with no behavior change at all** is almost never a stubborn model. Models drift, hedge, and partially comply — they rarely produce byte-identical wrong output across genuinely different prompts. Perfect stability under change means something upstream is deciding.

## Probe the decision directly

The cheapest useful eval is a handful of inputs run against the real model with the real schema, printing only the decision you care about:

- Take the *actual* decision function (the router call, the tool-choice turn), not a reconstruction of it.
- Feed 5-10 inputs spanning the boundary: clear positives, clear negatives, and the near-misses — questions *about* the action, negated forms, other languages, the phrasing that failed in production.
- Print the decision, not the prose. A table of input → chosen enum value is worth more than a transcript.
- Run it against production config where possible; a probe against different model settings tests a different system.

This catches the two failures a unit test cannot: the model choosing a schema-valid but semantically wrong value, and the model refusing to choose at all.

## Read what the agent didn't do

When analyzing transcripts, the omissions carry more signal than the actions. Look for the tool that should have been called and wasn't, the discovery step skipped, the clarification never asked. An agent that claims an action it never took is reporting a prompt failure, not a hallucination quirk.

## Regression: encode the invariant, not the incident

Once a class of bug is understood, leave behind a test that fails on the *class*:

- Assert the wiring, not the wording: that the router's decision reaches the value that ships, that every enum value in a schema has a handler, that a create-tool's undo counterpart is loaded alongside it.
- Prefer an invariant derived from the data (iterate the schema's enum, iterate the loaded tool set) over a hand-listed pair, so tomorrow's addition is covered without anyone remembering.
- **Verify the test fails.** Break the fix deliberately, watch it go red, restore. An assertion that has never failed is a claim, not a guard.

## Judge quality, not just validity

Schema-valid output can be semantically wrong — the classic case is a model collapsing onto whichever enum value reads as the safe default and never selecting the sharper one. A validity rate near 100% with degraded meaning is worse than a slightly lower rate with correct choices. Measure the decision, not the parse.

## When to stop tuning the prompt

If a behavior must hold — not "should usually" — stop persuading and move it into code: a normalization function, a schema constraint, a guaranteed loop bound. Prompts are the right home for judgment; invariants belong in the deterministic layer. The reliable division: the model decides *which*, the code enforces *that it is one of these and that it takes effect*.

## Distilled directives

- Prove the prompt reaches the model before debugging the model.
- Byte-identical output across different prompts means something upstream decides.
- Probe the real decision function with boundary inputs; print decisions, not prose.
- Read omissions in transcripts; a claimed-but-untaken action is a prompt failure.
- Encode invariants as data-derived tests, and watch them fail once.
- Measure semantic quality, not schema validity.
- What must hold goes in code; what needs judgment stays in the prompt.
