# Architecture and API design

Use Rust types to express domain truth and resource ownership. Do not turn every concept into a crate, trait, generic, lifetime parameter, or macro.

## Model invariants

Prefer:

- Newtypes for identifiers, units, validated strings, and distinct numeric domains.
- Enums for closed alternatives and state transitions.
- Private fields plus checked constructors for values with invariants.
- Checked arithmetic for bounded counters, sizes, money, and timestamps.
- Explicit domain commands/results instead of boolean flag combinations.

Example:

```rust
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct AmountMinor(i64);

impl AmountMinor {
    pub fn checked_add(self, other: Self) -> Option<Self> {
        self.0.checked_add(other.0).map(Self)
    }
}
```

Currency must be a separate validated value; an amount alone is not money.

Do not make construction impossible for persistence/serialization without defining a safe reconstruction boundary. Validation belongs where untrusted or stored data crosses into trusted domain state.

## Ownership and borrowing

Choose ownership from lifetime truth:

- Borrow for scoped read-only access.
- Mutably borrow for exclusive scoped mutation.
- Own data that must outlive the caller or cross task/thread boundaries.
- Use `Arc` only for real shared ownership; it does not make interior state safe.
- Use `Cow` when both borrowed and owned representations are measurably useful.

Do not add explicit lifetimes until elision cannot express the relation. Avoid self-referential designs unless a proven requirement justifies pinning or a specialized abstraction.

## Traits, generics, and dynamic dispatch

Use a trait when there is a real behavioral contract with multiple implementations, a test seam, or an extension boundary.

- Generics give static dispatch and compile-time composition but increase monomorphization and API surface.
- `dyn Trait` gives runtime substitution and can reduce monomorphization, but requires object safety and allocation/indirection decisions.
- Enums are often clearer for a closed set of implementations.
- Concrete types are best when substitution is not a requirement.

Define traits near the consumer when they describe what the consumer needs. Do not mirror every struct with a trait.

## Crate and module boundaries

Create a crate boundary for independent publication, target/toolchain separation, dependency isolation, or a meaningful compile/security boundary. Prefer modules for ordinary internal organization.

Keep dependency direction explicit:

- Domain logic should not depend on HTTP, database, telemetry, or async runtime details unless those semantics are truly part of the domain.
- Application orchestration owns ports needed from infrastructure.
- Adapters translate external errors/data into application contracts.
- A simple CRUD service may not benefit from formal DDD or hexagonal layers.

Preserve an established architecture unless a measured problem justifies migration.

## Public API contract

For public libraries:

- Keep exported types and trait bounds minimal.
- Use `#[must_use]` where silently ignoring a value is likely a bug.
- Return iterators/borrows only with stable lifetime semantics.
- Avoid exposing dependency types unless that dependency is intentionally part of the contract.
- Use `non_exhaustive` only when downstream construction/matching tradeoffs are understood.
- Seal traits when external implementations would prevent safe evolution.
- Document panics, errors, safety, cancellation, blocking, allocation, and platform behavior.

Test documentation examples and public API compatibility. A semver checker assists review; it does not decide whether a behavioral change is breaking.

## Typestate and state machines

Typestate can prevent invalid call order when states are few and transitions are compile-time visible. Runtime state machines are better when state is persisted, externally driven, numerous, or dynamically recovered.

Do not encode distributed state solely in generic parameters. Database/event invariants still require transactions, uniqueness, idempotency, and recovery.

## Interior mutability and synchronization

- `Cell`/`RefCell` enforce borrowing at runtime in single-threaded contexts.
- `Mutex`/`RwLock` protect shared state; choose from measured contention and critical-section behavior.
- Async mutexes are for guards held across `.await`; ordinary mutexes can be correct for short non-awaiting critical sections.
- Actors/tasks can own mutable state and receive bounded messages.

Never hold a non-designed lock across `.await`. Define lock ordering when multiple locks exist. Poisoning policy and recovery must reflect whether the protected invariant can still be trusted.

## Review questions

- Which invalid states remain representable, and why?
- Which types cross trust, thread, process, FFI, storage, or version boundaries?
- Is every trait/generic/crate buying a current property?
- Can public callers depend on an accidental dependency type or behavior?
- Are time, randomness, configuration, and I/O injectable at the domain boundary?
- Do retry and concurrency preserve the same domain invariant?
