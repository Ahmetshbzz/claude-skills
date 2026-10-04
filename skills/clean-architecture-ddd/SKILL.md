---
name: clean-architecture-ddd
description: Use when designing domain-heavy services - DDD aggregates and bounded contexts, CQRS, event-driven flow, Clean Architecture, or splitting a monolith.
---

# Clean Architecture + DDD + CQRS

Enterprise system architecture. Language-agnostic — applicable in Go, TypeScript, Python, or Java.

Dependency flow: Infrastructure → Application → Domain. The domain imports nothing external.

## When to use
- Designing a service with complex business logic
- Splitting a monolith into bounded contexts
- Separating read and write models with CQRS
- You need an audit log, temporal queries, or event replay
- The team is 5+ and there are 3+ subdomains

## When not to use
- A simple CRUD-heavy application
- A prototype or a one-week project
- The team is not familiar with DDD patterns — teach first

## References
- `references/overview.md` — layered architecture, bounded context, folder layout
- `references/patterns.md` — value object, entity, aggregate, repository, domain service, CQRS, event-driven, outbox
- `references/examples.md` — Go and TypeScript code examples
- `references/sources-and-confidence.md` — primary sources, version verification, confidence levels
