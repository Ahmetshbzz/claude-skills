# Evidence map

Research results are bounded by their model, prompt, population, language, interface, benchmark, and date. Use them to form hypotheses, not universal product rules.

## Research references

- [Jones and Bergen, human versus AI Turing-test study](https://doi.org/10.1073/pnas.2524472123) — evidence that persona prompting affected judgments in one experimental protocol; not proof that persona is always the largest lever or that deception is a valid product goal.
- [Meena](https://arxiv.org/abs/2001.09977) — SSA and perplexity observations for a 2020 model/data setup; not a universal quality metric or training prescription.
- [PersonaPlex](https://research.nvidia.com/labs/adlr/personaplex/) — reported duplex voice architecture and benchmark results; verify the paper, model card, code/weight licenses, data description, language limits, and hardware for the target deployment.
- [Full-Duplex-Bench](https://arxiv.org/abs/2503.04721) — candidate classes for turn-taking evaluation; extend with product languages, devices, accessibility, safety, and network conditions.
- [OpenAI Model Spec](https://model-spec.openai.com/) and [Anthropic character research](https://www.anthropic.com/research) — provider-specific behavior/character materials; do not generalize without target-model evals.
- [EU AI Act](https://eur-lex.europa.eu/eli/reg/2024/1689/oj), [GDPR](https://eur-lex.europa.eu/eli/reg/2016/679/oj), and [ICO biometric guidance](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/lawful-basis/biometric-data-guidance-biometric-recognition/) — legal primary/guidance sources; application requires jurisdiction-specific counsel.
- [WCAG 2.2](https://www.w3.org/TR/WCAG22/) and platform accessibility guidance — accessibility baselines that require product-specific testing.

## Confidence rules

- High: repeated evidence on the deployed product with representative users, held-out scenarios, target devices, consent, and non-compensatory safety/privacy/accessibility gates.
- Medium: primary research or provider guidance that has not yet been reproduced on the target topology.
- Low: vendor comparisons, detector scores, community phrase catalogs, isolated transcripts, self-reported benchmark leadership, or fixed universal thresholds.

Record study limitations and reverify on every model, voice, prompt, tool, memory, locale, client, device, network, or policy change.
