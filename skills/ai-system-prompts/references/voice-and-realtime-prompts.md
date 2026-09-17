# Voice and Realtime Agent Prompts

Primary source: OpenAI's realtime prompting guidance for speech-to-speech models (gpt-realtime family), plus the general agent principles in `SKILL.md`. Speech models are prompted differently from text models — a prompt tuned for chat does not transfer unchanged.

## Why this is its own discipline

A realtime model produces audio in one pass with no draft to revise, under latency pressure, against a transcript that may be noisy or partially unintelligible. Three consequences:

- **Instructions are followed more literally and more shallowly.** Long reasoning-style paragraphs lose to short, declarative bullets.
- **Wording is load-bearing at the token level.** Small phrasing changes flip behavior; one documented case is swapping "inaudible" for "unintelligible" in the unclear-audio rule, which improved noisy-input handling on its own.
- **Sample phrases are followed closely.** This is the one place where exemplars are a legitimate tool rather than an over-fit risk — with the caveat below.

## Turn-based vs full-duplex — know which one you're prompting

Two generations are in production and they need different instructions.

**Turn-based** speech-to-speech (the gpt-realtime family) waits for silence to decide the user finished. The prompt's job is mostly *what* to say and when to call tools.

**Full-duplex** (OpenAI's GPT-Live generation) listens and generates continuously, re-deciding many times per second whether to speak, keep listening, pause, interrupt, or call a tool. Turn-taking becomes a behavior the model *chooses*, which means it is now something your prompt is responsible for:

- **Say what silence means.** A pause is ambiguous — thinking, breathing, reading something, waiting for you. State which pauses are invitations and which are not, in plain words. Absent guidance the model fills every gap.
- **Set an interruption policy.** When may it cut in — a factual correction, a safety issue, the user talking to someone else in the room? Prefer one stated principle ("interrupt only when continuing would waste their time or mislead them") to a list of cases.
- **Govern backchannels.** Continuous acknowledgement ("mhm", "got it") is a real capability of these models and reads as attentive at the right density and as parroting above it. If you want it, say so and bound it; if you don't, say that.
- **Resuming after an interruption is its own behavior.** State whether it picks up where it left off or drops the thread and follows the user — silence on this produces a model that restarts its whole sentence.
- **Latency has a floor now.** With a model that can act mid-utterance, a slow tool call is audible dead air. Decide explicitly whether it fills the gap, says one short thing, or stays quiet.

Everything else in this file applies to both.

## Structure the prompt in named sections

The guide's working skeleton (drop sections you don't need, add domain ones you do):

Role & Objective · Personality & Tone · Context · Reference Pronunciations · Tools · Instructions / Rules · Conversation Flow · Safety & Escalation

Sectioning matters more here than in text prompts: it gives short rules a home and keeps the model from blending persona guidance into task logic.

## Formatting rules specific to speech models

- **Bullets beat paragraphs.** Clear short bullets outperform prose for rules.
- **Capitalize the few rules that must hold.** Capitalization is a genuine emphasis signal for these models — reserve it for the handful of invariants, or it stops meaning anything.
- **Write conditionals in words, not symbols.** "IF MORE THAN THREE FAILURES THEN ESCALATE" beats `IF x > 3 THEN ESCALATE`.
- **Ambiguity and conflicting instructions degrade performance faster than in text.** Two rules that compete produce audible flailing, not a quiet compromise.

## Sample phrases — the one sanctioned use of exemplars

Speech models imitate the register they're shown, so a short set of exemplar lines is how you convey *manner* (warmth, brevity, how a confirmation sounds). Two constraints:

- **Exemplars illustrate manner, never a decision boundary.** The moment a sample phrase encodes *when* to do something, you are back to over-fitting: state the predicate instead.
- **Always pair them with a variety constraint** — explicitly discourage repeating the same phrasing and encourage synonyms and alternate sentence structures. Without it the model recites your samples verbatim, every call, and the persona reads as a hold-message loop.

## Tools in a voice context

- **Preload what the user can ask for suddenly.** Voice requests arrive as short imperatives ("cancel that", "hang up", "stop"). A tool that requires a discovery round-trip is a tool the model will sometimes skip while still *saying* it did the thing — which is worse than not having it. Load the interactive core; leave the long tail discoverable.
- **Load create/undo as a pair.** If setting something is preloaded and cancelling it is not, the user can create by voice and cannot revoke by voice.
- **Speak a short preamble only where a call is slow enough to need one**, and vary the wording. Otherwise the normal rule holds: no narration, no tool names.
- **Keep reasoning effort low by default** for production voice agents and raise it only where latency tolerance and task complexity justify it.

## Unclear audio and entity capture

- Give an explicit rule for unintelligible input — ask for a repeat rather than guessing — and choose the wording deliberately.
- For alphanumerics, names, addresses and other exact entities, state that they are read back and confirmed. Speech models are far better at this than they were, but only when told to do it.

## Iterate, don't one-shot

Start with a minimal prompt, run realistic evaluations, and add a rule only for a behavior that actually failed. Because small wording changes make or break behavior here, treat every edit as something to measure — see `evaluating-prompts.md`.

## Distilled directives

- Section the prompt; short bullets, not paragraphs.
- Capitalize only the few invariants; write conditionals in words.
- Exemplars convey manner only, always with a variety constraint.
- Preload suddenly-invoked tools and create/undo pairs; leave the tail discoverable.
- Explicit unclear-audio rule; read back exact entities.
- Low reasoning effort by default; measure every wording change.
- On full-duplex models, prompt turn-taking itself: what silence means, when to interrupt, backchannel density, how to resume, what fills tool latency.
