# Human-Like AI Research — Sources & Confidence

Evidence base for the `human-like-ai` skill (`../../skills/human-like-ai/`). Compiled 1 August 2026 via parallel web research (Brave/Tavily/Exa/arXiv/DDG) for the Lexa companion product — goal: make an LLM product read, converse, and behave like a person rather than a model, across prompt, system, training, voice, and eval layers.

## Method

Four research passes: (1) AI-writing tells + humanizer/detector literature; (2) fine-tuning for human-likeness (SFT/DPO/character training); (3) Turing-test evidence (UCSD studies); (4) voice/full-duplex + companion-product design (XiaoIce, Replika, EQ-Bench, Meena/SSA). Findings cross-checked across independent sources; the skill's `references/source-map.md` carries the per-source table. No code was built or run; this is documentation analysis.

## Confidence summary

**High confidence (peer-reviewed or multi-source convergent):**
- Persona specificity is the largest known prompt-layer lever on judged human-likeness: UCSD 3-party Turing test, GPT-4.5 at 73% (specific persona) vs 36% (plain "act human"), ~300 participants (arXiv:2503.23674, preprint — methodology public, widely covered).
- Transcript judges can't reliably distinguish: displaced/inverted Turing tests at below-chance accuracy; best GPT-4 witness picked *over* actual humans (arXiv:2407.08853).
- SSA (sensibleness + specificity per-turn) as a workable human-likeness metric; humans ~86%, Meena ~79% (arXiv:2001.09977); perplexity strongly correlates with SSA.
- XiaoIce doctrine: EQ+persona-first design, CPS (conversations/session) as north star (ACL 2020).
- Human turn gaps ~200–250ms median; full-duplex eval classes = pause handling, backchanneling, turn-taking, interruption (FD-SLM survey arXiv:2509.14515; Full-Duplex-Bench).
- DPO mechanics (arXiv:2305.18290) and the style-pair recipe for register steering.
- Companion attachment is real and creates duty of care (Replika/companion HCI literature).

**PersonaPlex deep-read (1 August 2026 — research page, HF model card, GitHub README):**
- PersonaPlex-7B-v1 (NVIDIA ADLR, Jan 2026, arXiv:2602.06053): 7B Moshi-based full-duplex speech-to-speech model; Helium backbone, Mimi codec (24kHz), Temporal+Depth Transformers, Inner Monologue; voice prompt (18 shipped embeddings: NATF/NATM/VARF/VARM) + free-text persona prompt conditioning.
- Both-way interruption confirmed: user barge-in yields instantly; model overlaps/backchannels/takes floor — duplex behavior learned from two-channel data, not rules. Random topic shifts (sudden "I love dogs, not cats") handled via Helium's broad pretraining (OOD generalization is documented, e.g. the astronaut reactor prompt).
- Training recipe: from Moshi weights; <5,000 h directed synthetic conversations (ChatterboxTTS/Resemble + TortoiseTTS voices) for task/persona adherence + Fisher English (~7,303 real calls ≤10 min) for real speech patterns; blend bridged by shared hybrid prompt + voice conditioning. "Disentangled speech naturalness and task-adherence."
- Bench (FullDuplexBench, self-reported on A100): smooth-turn latency 0.170s, user-interruption latency 0.240s, TOR 0.908/0.950, backchannel TOR 0.273; outperforms open+commercial systems; ServiceDuplexBench extension announced.
- Licensing: code MIT, weights NVIDIA Open Model License, Moshi base CC-BY-4.0; card says "ready for commercial use"; runs on A100/H100, ~15GB, `pip install moshi/.`, 238k+ HF downloads/month.
- **Limitation for Lexa's multilingual plan: English-only** (Helium backbone + English data). The multilingual pathway (backbone swap vs text-stream fine-tune; culture-specific turn norms; consent-first call corpus as a Turkish Fisher) is written into `training-for-human-likeness.md`.

**Medium-high (official lab material / public repos):**
- Anthropic character training + persona vectors (trait directions, FT-drift monitoring); OpenAI Model Spec as training artifact; the GPT-4o sycophancy episode as the warmth-maxing failure mode.
- *Open Character Training* (arXiv:2511.01689) as the open replication path.
- EQ-Bench 3 (public repo) for multi-turn EQ role-play evals.
- Open full-duplex models (Moshi/Kyutai, PersonaPlex) as the voice reference stack.

**Medium (practitioner/vendor material, used for practice not numbers):**
- Wikipedia *Signs of AI writing* as the community tells catalog (high for text; conversational equivalents are our synthesis).
- Detector-vendor perplexity/burstiness figures (directionally solid, exact ranges vendor-specific).
- "Humanize your LLM" LoRA+DPO writeups (recipe credible; effect sizes from single reports).
- The Anthropic "Teaching Claude Why" (2026) principles-vs-behaviors result — reported via secondary coverage; treat as strong-but-new.

**Unverified / flagged:**
- Exact current benchmark leaderboards and voice-model latency claims — snapshot-dated; the skill instructs re-fetching.
- Turkish-conversational-corpus availability for SFT — not surveyed; needs its own pass before any Lexa training run.
