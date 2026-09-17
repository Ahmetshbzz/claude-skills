# Enterprise skill catalog

Source-of-truth workspace for personal Claude Code, Codex, and Command Code skills. Every package contains a concise trigger hub, CLI metadata, primary-source/confidence notes, focused references, and a versioned scenario suite.

## Catalog

| Skill | Command | Purpose |
|---|---|---|
| `ai-system-prompts` | `/ai-system-prompts` | Prompt contracts, tool schemas, behavior policy, safety, and evals. |
| `auth` | `/auth` | Authentication, OAuth/OIDC, sessions, passkeys, authorization, SSO, and SCIM. |
| `bun-elysia` | `/bun-elysia` | Production Bun and Elysia services. |
| `ecommerce` | `/ecommerce` | Money-safe commerce, inventory, checkout, payments, orders, and fulfillment. |
| `expo-56` | `/expo-56` | Version-pinned Expo SDK 56 work and SDK 55 to 56 migration. |
| `ffmpeg` | `/ffmpeg` | FFmpeg/libav transcoding, streaming, codecs, HDR, acceleration, security, and operations. |
| `go-backend` | `/go-backend` | Production Go services, APIs, workers, CLIs, and libraries. |
| `heroui-native` | `/heroui-native` | HeroUI Native for Expo and React Native. |
| `heroui-web` | `/heroui-web` | HeroUI React v3 web integration and migration. |
| `human-like-ai` | `/human-like-ai` | Natural, safe, accessible, and non-deceptive conversational/voice AI. |
| `nextjs` | `/nextjs` | Production Next.js App Router applications. |
| `postgres` | `/postgres` | PostgreSQL schema, query, RLS, migration, backup, and operations. |
| `python` | `/python` | Production Python applications and libraries with uv. |
| `react-vite` | `/react-vite` | React SPAs with Vite and the TanStack ecosystem. |
| `rust` | `/rust` | Production Rust services, CLIs, libraries, async systems, and FFI. |
| `security` | `/security` | Authorized architecture, defense, incident response, hardening, and testing. |
| `swift` | `/swift` | Production Swift apps and packages for Apple platforms. |
| `typescript` | `/typescript` | Strict production TypeScript with boundary validation and Bun tooling. |
| `zustand` | `/zustand` | Production Zustand 5 stores, selectors, persistence, SSR, and testing. |

Claude Code explicit invocation uses `/<skill>`. Codex prompts use `$<skill>`. Command Code discovers the shared package through `~/.agents/skills`; automatic selection uses each package's `description`.

## Package contract

```text
skills/<name>/
  SKILL.md
  agents/openai.yaml
  references/sources-and-confidence.md
  references/*.md
evals/<name>/scenarios.yaml
```

`SKILL.md` is the small routing and invariant layer. Detailed, volatile, or specialty guidance belongs in one-level references. Every description starts with `Use when` and stays short so Codex can load the full personal catalog without shortening descriptions to fit its skills context budget.

## Install and verify all CLIs

The linker refuses to replace a real file or directory. It creates or repairs only per-skill symlinks under the three destination directories.

```bash
uv run python scripts/link_skills.py --source . --apply
uv run python scripts/link_skills.py --source .
```

Expected destinations:

```text
~/.claude/skills/<name> -> <workspace>/skills/<name>
~/.codex/skills/<name>  -> <workspace>/skills/<name>
~/.agents/skills/<name> -> <workspace>/skills/<name>
```

Restart existing Claude Code, Codex, and Command Code sessions after catalog/frontmatter changes so discovery state is rebuilt.

## Validate

```bash
uv run --with pyyaml python -m unittest tests/test_validate_skills.py tests/test_link_skills.py
uv run --with pyyaml scripts/validate_skills.py
```

The validator checks exact frontmatter, concise trigger descriptions, package names, local Markdown links, source/confidence notes, OpenAI metadata, at least five structured eval scenarios per skill, and README inventory parity.

## Maintenance gates

1. Verify the installed/deployed version before version-sensitive advice.
2. Prefer primary specifications and official documentation; record uncertainty and review date.
3. Add or update a failing scenario before changing behavior.
4. Keep security, authorization, money, idempotency, cancellation, accessibility, and destructive-operation boundaries explicit.
5. Run static validation, package-specific runtime checks, and real Claude Code/Codex discovery tests before claiming completion.

## Skills backed by live tools

Most packages are self-contained reference material. `swift` additionally ships
`scripts/apple_docs.py`, which queries Xcode's on-disk documentation index for
exact API signatures rather than recalling them. It depends on the companion
project [apple-docs-mcp](https://github.com/Ahmetshbzz/apple-docs-mcp).

## License

MIT — see [LICENSE](LICENSE).
