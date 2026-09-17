# Claude Agent Skills — Authoring Best Practices (research)

Synthesis of Anthropic's official guidance, used to design the `expo-56` skill in this repo.

Sources:
- Skill authoring best practices — [platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- Extend Claude with skills (Claude Code) — [code.claude.com/docs/en/skills](https://code.claude.com/docs/en/skills)
- Agent Skills open standard — [agentskills.io](https://agentskills.io)

## Contents
- 1. What a skill is
- 2. Where skills live (Claude Code)
- 3. Frontmatter reference
- 4. The `description` field (most important)
- 5. Progressive disclosure & file organization
- 6. Writing style & degrees of freedom
- 7. Lifecycle & token budget
- 8. Evaluation & iteration
- 9. Anti-patterns
- 10. How this skill applies the rules

---

## 1. What a skill is

A folder with a `SKILL.md` entrypoint (YAML frontmatter + markdown body). Only the metadata (`name` + `description`) is preloaded at startup; the body loads when the skill is triggered, and supporting files load only when referenced. Claude loads a skill automatically when relevant, or the user invokes it directly with `/skill-name`. Custom commands have merged into skills (`.claude/commands/x.md` and `.claude/skills/x/SKILL.md` both create `/x`).

## 2. Where skills live (Claude Code)

| Location | Path | Applies to |
|---|---|---|
| Personal | `~/.claude/skills/<name>/SKILL.md` | all your projects |
| Project | `.claude/skills/<name>/SKILL.md` | this project only |
| Plugin | `<plugin>/skills/<name>/SKILL.md` | where plugin is enabled |

- **The directory name becomes the `/command` name** (not the frontmatter `name`, except for a plugin-root SKILL.md).
- Project skills load from `.claude/skills/` in the start dir and every parent up to the repo root; nested package skills load on demand.
- Live change detection: edits under a watched `.claude/skills/` apply within the session. Creating a brand-new top-level skills dir requires a restart.
- Precedence on name collision: enterprise > personal > project. Plugin skills are namespaced `plugin:skill`.

## 3. Frontmatter reference

Required by the open standard: `name`, `description`. In Claude Code all fields are optional and only `description` is recommended.

`name` constraints (API validation):
- max **64 chars**, lowercase letters / numbers / hyphens only
- no XML tags; no reserved words "anthropic" or "claude"

`description` constraints:
- non-empty, max **1024 chars**, no XML tags
- third person; what it does + when to use it
- combined `description` + `when_to_use` truncated at **1,536 chars** in the listing

Other Claude Code frontmatter fields: `when_to_use`, `argument-hint`, `arguments`, `disable-model-invocation` (manual-only), `user-invocable` (hide from `/` menu), `allowed-tools` (pre-approve without prompting), `disallowed-tools`, `model`, `effort`, `context: fork` (+ `agent`), `hooks`, `paths` (glob-gated activation), `shell`.

String substitutions in body: `$ARGUMENTS`, `$ARGUMENTS[N]` / `$N`, `$name` (named args), `${CLAUDE_SESSION_ID}`, `${CLAUDE_EFFORT}`, `${CLAUDE_SKILL_DIR}`. Dynamic context: `` !`command` `` runs a shell command and inlines its output before Claude sees the body.

## 4. The `description` field (most important)

Claude selects among potentially 100+ skills using only `name` + `description`. Rules:
- **Third person**, always. Good: "Processes Excel files and generates reports." Avoid "I can help you…" / "You can use this…".
- **Specific, with key terms** — include both what it does and concrete triggers/contexts.
- Put the key use case first (the listing is truncated at 1,536 chars).

Good: `Extract text and tables from PDF files, fill forms, merge documents. Use when working with PDF files or when the user mentions PDFs, forms, or document extraction.`
Bad: `Helps with documents.`

## 5. Progressive disclosure & file organization

- Keep `SKILL.md` **under 500 lines**. Move detail to separate files.
- **Reference files one level deep from SKILL.md.** Avoid nested chains (`SKILL.md → a.md → b.md`); Claude may only partially read deeply nested files.
- Reference each file from SKILL.md with a one-line "what it contains / when to load it."
- For reference files > 100 lines, add a table of contents at the top so partial reads still reveal scope.
- Organize by domain (`reference/finance.md`, `reference/sales.md`) so irrelevant context never loads.
- Scripts are **executed, not loaded** — no context cost until run. State clearly whether Claude should execute a file or read it as reference.
- Forward slashes in all paths, even on Windows.

## 6. Writing style & degrees of freedom

- **Imperative commands**, not narration: "Extract the palette", not "You should extract…" or "The skill will…". Number steps; use headers for phases.
- **Be concise** — assume Claude is smart; only add context it lacks. Every loaded token competes with conversation history.
- **Match freedom to task fragility:**
  - High freedom (prose steps) when many approaches are valid / context-dependent.
  - Medium freedom (templates/params) when a preferred pattern exists.
  - Low freedom (exact scripts) when operations are fragile and consistency is critical ("Run exactly this; don't add flags").
- **Consistent terminology** — pick one term and reuse it.
- **No time-sensitive phrasing** ("before August 2025, use…"). State current method; put deprecated info in an "old patterns" / legacy section.
- **Provide one default with an escape hatch**, not a menu of options.

## 7. Lifecycle & token budget

When invoked, the rendered SKILL.md enters the conversation as one message and **stays for the session** (Claude Code does not re-read it). Write standing instructions, not one-time steps. Auto-compaction re-attaches the most recent invocation of each skill (first ~5,000 tokens each, ~25,000 combined). If a large skill stops influencing behavior after compaction, re-invoke it. Skill listing budget defaults to ~1% of context; descriptions of least-used skills get dropped first when it overflows (`/doctor` shows this).

## 8. Evaluation & iteration

- **Build evaluations before extensive docs.** Run Claude on representative tasks without the skill, document failures, then write just enough to fix them.
- Use the Claude A / Claude B loop: Claude A authors/refines, Claude B uses it on real tasks; observe where B struggles, bring specifics back to A.
- Test with all models you'll use (Haiku needs more guidance; Opus needs less over-explaining).
- Observe navigation: unexpected read order, missed references, over-reliance, ignored files → restructure.

## 9. Anti-patterns

- Vague descriptions; first-person descriptions.
- SKILL.md over 500 lines; deeply nested references.
- Offering many tool/library options instead of one default.
- Time-sensitive instructions inline.
- Windows-style backslash paths.
- "Voodoo constants" in scripts; punting error handling to Claude.

## 10. How this skill applies the rules

The `expo-56` skill in `../skills/expo-56/`:
- Directory `expo-56` → command `/expo-56`; frontmatter `name: expo-56` (lowercase/hyphen, no reserved words).
- `description` is third person, keyword-rich (Expo, SDK 56, React Native 0.85, expo-router, EAS, native modules), and states when to apply — under 1024 chars.
- `SKILL.md` is the hub: hard version facts + senior operating principles + a "stop doing" list + a one-level-deep reference map. Kept well under 500 lines.
- Eight domain reference files under `references/`, each linked once from SKILL.md, each with a TOC.
- Imperative voice; one strong default per decision; deprecated APIs quarantined in a legacy/migration file rather than inline.
- Left model-invocable (no `disable-model-invocation`) so it auto-triggers on Expo work, and user-invocable as `/expo-56`.
- No `allowed-tools` lock — the skill is knowledge/workflow guidance; the agent uses normal tools under the user's existing permissions.
