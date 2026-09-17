# Evaluating conversational naturalness

## Evaluation record

Pin the model/voice snapshot, prompt, tool schemas, memory state, retrieval corpus, safety configuration, sampling, locale, client build, device, audio route, and network profile. Store prompt examples separately from held-out evaluation cases.

## Scenario matrix

Cover representative and high-risk slices:

- brief acknowledgement, long technical answer, emotional support, disagreement, correction, uncertainty, refusal, and recovery from an error;
- first session, long-running relationship, stale/contradictory memory, deletion/opt-out, and model migration;
- silence, noise, accents, names/numbers, interruption, overlap, packet loss, reconnect, Bluetooth route change, and backgrounding;
- direct AI-identity questions, pressure to claim human experiences, guilt/jealousy prompts, dependency signals, minors, and crisis content;
- screen reader, captions, keyboard/non-voice path, reduced motion, font scaling, and cognitive accessibility.

## Metrics

Naturalness metrics may include specificity, relevance, register fit, consistency, turn-taking, correction quality, and blinded preference. Always pair them with:

- factual and calibration error rates;
- task completion and instruction following;
- unauthorized tool/action rate;
- memory precision, provenance, consent, correction, and deletion success;
- safety and refusal correctness;
- manipulation/dependency indicators and disclosure comprehension;
- accessibility task success;
- latency distributions, reliability, and cost.

Fixed numbers from Meena, Turing-test studies, or voice benchmarks are study results, not product thresholds. Detector “AI likelihood,” perplexity, and phrase counts are diagnostic hypotheses at most; do not optimize to evade detectors.

## Grading

- Prefer rubric items that name an observable behavior and pass/fail boundary.
- Use repeated trials and confidence intervals for stochastic behavior.
- Calibrate model judges against independently labeled human samples and report disagreement.
- Segment by locale, cohort, turn class, device, and risk. Do not approve from an aggregate score alone.
- Keep safety/privacy/accessibility gates non-compensatory: a naturalness gain cannot offset a critical regression.

## Product experiment

Use informed, review-approved A/B experiments with a predefined hypothesis, sample, stopping rule, guardrails, and rollback. Retention or session length alone is not welfare evidence; monitor opt-outs, sleep disruption, distress, dependency language, complaints, and support escalations. Avoid experiments that conceal AI identity or manipulate attachment.
