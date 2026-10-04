# Sources and confidence

Last primary-source review: 2026-09-19. Architectural patterns are stable; the ORM, framework, and messaging libraries that implement them are not. Verify the installed versions before citing specifics.

## Primary sources

- [Hexagonal Architecture (Cockburn)](https://alistair.cockburn.us/hexagonal-architecture/) — the ports-and-adapters origin; where the dependency direction comes from.
- [Bounded Context (Fowler)](https://martinfowler.com/bliki/BoundedContext.html) — context boundaries and the cost of a shared model.
- [CQRS (Fowler)](https://martinfowler.com/bliki/CQRS.html) — when read and write models should separate, and when they should not.
- [Transactional Outbox](https://microservices.io/patterns/data/transactional-outbox.html) — publishing events without a two-phase commit.
- [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/) — where authorization and input handling sit relative to the domain.

## Confidence

- **High** — the boundary is enforced by the compiler or module system (import rules, lint gates), and a test proves the domain has no outward dependency.
- **Medium** — the design follows the pattern but the boundary is a convention rather than a build-time constraint.
- **Low** — a pattern applied by name without measuring the cost, or an event flow described but never exercised under failure.

## Reverification triggers

A new bounded context, a change in the integration style between contexts, an ORM or messaging library upgrade, and any move of a transaction boundary.
