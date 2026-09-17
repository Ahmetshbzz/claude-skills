# Training for conversational naturalness

Training is justified only after the deployed prompt/system path is measured and the remaining limitation is attributable to the model rather than retrieval, memory, UI delivery, latency, or product policy.

## Data governance first

- Establish provenance, license, consent, purpose limitation, retention, deletion, access, residency, and subgroup coverage before collection.
- Separate consent for service operation, quality review, model training, speaker recognition, and voice cloning.
- Remove secrets and unnecessary identifiers; document redaction limits and derived-data deletion.
- Do not assume every voice recording is legally “biometric data” or that none is. Classification depends on purpose and jurisdiction; obtain counsel.
- For minors or vulnerable populations, use explicit policy, guardian/legal analysis where applicable, conservative collection, and human oversight.

## Dataset design

- Represent the real locale, device, network, task, accessibility, and risk distribution.
- Keep train, validation, and test conversations separated by user/session/source to prevent leakage.
- Synthetic data is a hypothesis amplifier, not automatically safe or representative. Label provenance and test for teacher artifacts.
- Preference pairs must control factual content when the target is style; otherwise the optimization signal is confounded.
- Audit annotator instructions, pay, wellbeing, agreement, and subgroup bias.

## Method selection

Use supervised fine-tuning, preference optimization, adapters, or full-model training only when compatible with model/provider terms and the measured failure. Persona-vector or activation-steering research may support experiments but does not establish a stable production control.

Do not generalize Meena perplexity correlations, one Turing-test persona result, or PersonaPlex training scale into a universal recipe. Reproduce relevant ablations on the target languages and tasks.

## Release gates

Compare against the production baseline on held-out naturalness plus factuality, instruction following, tools, memory, safety, privacy, non-manipulation, accessibility, latency, and cost. Require repeated trials, slice analysis, human calibration, canary rollout, drift monitoring, rollback, and post-deployment deletion handling.

Reject a model that sounds more natural but is more sycophantic, deceptive, unsafe, inaccessible, or prone to unauthorized action.
