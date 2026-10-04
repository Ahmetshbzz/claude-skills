---
name: typescript-strict
description: Use when adding strict type safety to TypeScript - branded types, discriminated unions, exhaustiveness, Zod runtime validation, and Bun tooling.
---

# TypeScript Strict Patterns

No `any`. Use `unknown` plus narrowing. Compile-time and runtime type safety together.

## When to use
- Adding strict type safety to a TypeScript project
- Eliminating `any` usage
- Setting up runtime validation for external data (APIs, databases, user input)
- Keeping a domain model type-safe with branded types and discriminated unions
- Preventing impossible states through the type system

## Core principles
- No `any` — use `unknown` with Zod or a type guard
- No `enum` — use string literal unions
- No `as` casts outside narrowing — validate for real
- No `!.` non-null assertions
- `noUncheckedIndexedAccess: true`, so `arr[0]` is `T | undefined`

## References
- `references/overview.md` — tsconfig, Bun features, recommended stack
- `references/patterns.md` — any to unknown, branded types, discriminated unions, Result type, template literals, satisfies, generics, async patterns
- `references/examples.md` — Zod schemas, branded types, discriminated unions, Result, error hierarchies, tests
- `references/sources-and-confidence.md` — primary sources, version verification, confidence levels
