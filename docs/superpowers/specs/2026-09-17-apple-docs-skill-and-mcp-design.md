# Apple Documentation skill and MCP server — design

Date: 2026-09-17
Status: approved, implementing

## Problem

The `swift` skill ships static `references/*.md` files. They are useful for
architecture guidance but drift from the installed toolchain: the baseline says
Xcode 26.6 while the reviewing machine runs Xcode 27.0 with iOS 27 runtimes.
Signatures, availability, and new APIs are the parts most likely to be wrong and
most damaging when a model invents them.

Xcode installs a local copy of the Apple Developer Documentation asset. It looks
authoritative, but the body text is not readable in place:

- `index/index.json` (104 MB) holds only `{path, title, type}` nodes. The keys
  `abstract`, `declarationFragments`, and `primaryContentSections` appear zero
  times.
- `cache.db` holds 1269 compressed blobs whose magic `9b21f31f` matches none of
  LZ4, LZFSE, zlib, LZMA, or LZBITMAP when decoded through Apple's `libcompression`.
  Six algorithms were tried; all returned 0 bytes.
- `documentation-db/index.sql` (1.2 GB) is a vector store (`observations.embedding`,
  `partitions.centroid`) for Xcode's own semantic search, not prose.

So the asset cannot be read directly by an agent.

## What does work

Xcode 27 exposes an MCP service with 54 tools, including `DocumentationSearch`
("Searches Apple Developer Documentation using semantic matching"). Measured
behavior:

- Returns 19-20 documents per query with full `contents`, including fenced code
  examples, plus `uri`, `score`, and `kind`.
- Runs entirely offline. Isolated measurement of the `mcpbridge` process across
  three queries: 0 bytes in, 0 bytes out; latency 0.26-0.73 s (median 0.44 s).
- Published `uri` values match `/documentation/<path>` in the local `index.json`.

Constraints, all verified:

- Approval is required. An unapproved call returns
  `"This agent isn't approved to use Xcode's tools yet. Call XcodeOpenWorkspace
  or XcodeNewProject first"`.
- Approval is per-process. Approval granted to `python3.12` did not extend to a
  Bun-launched call, which was refused.
- Approval requires an open workspace, is scoped to a folder, and the observed
  grant expires after 24 hours.
- `mcpbridge` is not registered in any harness (`~/.claude.json`,
  `~/.codex/config.toml`, `~/.mcp.json`).

## Architecture

One implementation, two interfaces. Business logic is not duplicated.

```
~/Desktop/tools/apple-docs-mcp/          # single source of truth
├── pyproject.toml                        # apple-docs-mcp (server), apple-docs (CLI)
├── src/apple_docs_mcp/
│   ├── bridge.py                         # mcpbridge JSON-RPC client
│   ├── frameworks.py                     # offline index.json reader
│   ├── cli.py                            # apple-docs search|frameworks|status
│   └── server.py                         # MCP stdio adapter over the same core
└── tests/

~/Desktop/tools/claude-skills/skills/swift/
├── SKILL.md                              # thin: when to open, docs-before-signature rule
├── agents/openai.yaml
├── references/                           # 11 files, refreshed to Xcode 27 / Swift 6.3
└── scripts/apple_docs.py                 # discovery shim -> installed apple-docs CLI
```

`bridge.py` owns the protocol. `cli.py` and `server.py` are adapters; neither
re-implements the search. The skill shim resolves the CLI through `PATH` and
falls back to `uv run --project`, reporting clearly when neither is found.

## Error model

The tool never returns an empty success. Each failure is distinct and actionable:

| Condition | Signal |
|---|---|
| Xcode not running | `XcodeUnavailableError`, message names Xcode |
| No approved workspace | `NotApprovedError`, message names `XcodeOpenWorkspace` |
| Approval expired | `NotApprovedError` with expiry guidance |
| Bridge timeout | `BridgeTimeoutError` with the elapsed budget |
| Malformed bridge output | `BridgeProtocolError` with the offending frame |

Exit codes: 0 success, 2 unapproved, 3 Xcode unavailable, 4 timeout, 5 protocol.

## Testing

- Unit, no Xcode: frame parsing, error mapping, `isError` detection, framework
  list extraction from a fixture, chunked index scan.
- Integration, real bridge: three queries, assert document count and non-empty
  `contents`; assert unapproved path raises `NotApprovedError`.
- Contract: every returned `uri` is a `/documentation/...` path.

## Risks

- The MCP server's interpreter must be approved by Xcode separately. First run
  raises a dialog; this is expected and surfaced, not hidden.
- Approval expires every 24 hours.
- Without Xcode the live layer is unavailable; the static `references/` remain.
