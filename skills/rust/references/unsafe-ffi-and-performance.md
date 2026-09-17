# Unsafe, FFI, and performance

Unsafe Rust is a proof obligation. The compiler permits specific operations; it does not validate the surrounding contract. Keep the unsafe surface small and make safe callers unable to violate its preconditions.

## Before writing unsafe

1. State the required property and why safe Rust cannot currently express or meet it.
2. Measure the performance need if performance is the reason.
3. Search for a maintained safe abstraction whose contract matches.
4. Write the safety invariants and failure model.
5. Design the smallest raw boundary and a safe API around it.
6. Plan review and dynamic testing appropriate to the target.

Do not use unsafe to bypass borrow-checker design feedback without understanding the aliasing and lifetime truth.

## Safety contract

Every unsafe block/function/trait implementation must identify applicable preconditions:

- Pointer non-nullness, alignment, provenance, and valid allocation.
- Initialized bytes and valid value representation.
- Bounds and integer overflow.
- Aliasing and mutation exclusivity.
- Lifetime and deallocation authority.
- Thread affinity, concurrency, and reentrancy.
- Pinning and address stability.
- ABI, layout, calling convention, and target assumptions.
- Panic/unwind behavior.
- Foreign-library initialization and global-state requirements.

A `SAFETY:` comment explains why the immediately following operation satisfies the contract. Copying a generic phrase is not evidence.

## Safe wrapper design

- Construct only valid states.
- Tie borrowed outputs to the owner's lifetime.
- Use RAII for foreign resources.
- Prevent double close/free and use-after-close.
- Represent thread affinity so a value cannot be moved to an invalid thread.
- Do not implement `Send` or `Sync` unless the complete foreign and Rust mutation model proves it.
- Make callbacks unable to outlive captured state.
- Return typed failure for foreign null/error codes.

Audit `Drop`: partial initialization, panic, shutdown ordering, and foreign callbacks can make cleanup reentrant or unsafe.

## C ABI boundary

Define:

- Exact headers/library version and build/link mode.
- Integer widths, signedness, enums, struct layout, packing, and alignment.
- String encoding, NUL handling, and ownership.
- Buffer pointer/length/capacity semantics.
- Allocator pairing and deallocation function.
- Callback calling thread, lifetime, reentrancy, and unregister behavior.
- Global initialization and shutdown order.
- Error and thread-local state.

Use generated bindings where appropriate, but review the wrapper contract. Generated declarations do not make a C API safe.

No Rust panic or C++ exception may cross an ABI boundary that does not explicitly support unwinding. Catch at the boundary or configure a process-abort policy knowingly.

## Callbacks

- Keep callback state in a stable allocation for the registered lifetime.
- Use a documented ownership transfer for the opaque context pointer.
- Handle callback after cancellation/unregister races.
- Do not block an unknown foreign callback thread.
- Reenter foreign code only when its contract permits it.
- Synchronize shared state without assuming callbacks are serialized.

Test late callback, duplicate callback, concurrent callback, unregister during callback, and foreign shutdown.

## Miri and sanitizers

Miri can detect many classes of undefined behavior in code it can interpret, including invalid memory use and some aliasing/concurrency violations. It does not execute arbitrary native FFI and is not a proof of soundness.

Compiler sanitizers are nightly and target-dependent in the documented Rust interface. Address, leak, memory, and thread sanitizers cover different runtime behavior and may be incompatible with some dependencies/platforms.

Use layers:

- Code review against the written safety contract.
- Unit/property tests for safe wrapper semantics.
- Miri for interpretable unsafe logic.
- Native sanitizer builds for the real FFI/process boundary.
- Fuzzing of parsers and boundary inputs.
- Loom or targeted concurrency testing for modeled synchronization.
- Long-running leak and shutdown tests.

Passing any one layer does not prove absence of undefined behavior.

## Performance workflow

1. Define the production metric and representative workload.
2. Measure end-to-end and profile before optimizing.
3. Locate CPU, allocation, lock, I/O, cache, syscall, or copy cost.
4. Change one bottleneck with correctness tests intact.
5. Benchmark multiple runs and inspect variance/tail behavior.
6. Reprofile and validate memory, power, latency, and output semantics.

Use release settings matching production. Prevent the optimizer from removing benchmark work. Include warm-up, input distribution, hardware, toolchain, target features, allocator, concurrency, and thermal state.

Avoid speculative:

- Unsafe indexing.
- Custom allocators.
- Lock-free algorithms.
- SIMD intrinsics.
- Manual memory pools.
- Copies replaced by complex borrowing.

These can be justified only by measured bottlenecks and a maintainable safety/test contract.

## SIMD and target features

- Detect or dispatch CPU features safely at runtime when binaries span hosts.
- Do not execute instructions unsupported by the deployment CPU.
- Keep scalar/reference implementation for correctness comparison where practical.
- Test alignment, tail lengths, empty input, overflow, and cross-architecture behavior.
- Record compiler flags and target-cpu assumptions in release evidence.
