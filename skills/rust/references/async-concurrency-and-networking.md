# Async, concurrency, and networking

Async Rust provides cooperative concurrency, not automatic structure, cancellation, fairness, or backpressure. Every spawned task and queue needs an owner and a termination path.

## Task ownership

For each task define:

- Who starts it.
- Who owns its `JoinHandle` or membership in a task set/tracker.
- How it receives cancellation.
- Which resources it owns.
- How panic and error are observed.
- Whether shutdown waits, aborts, checkpoints, or transfers work.

Dropping a Tokio `JoinHandle` detaches the task. Use `JoinSet`, an owned task collection, or a tracker when lifecycle matters. A task registry must be bounded and drained.

## Structured shutdown

Use phases:

1. Receive shutdown signal or fatal supervisor error.
2. Stop accepting new work and fail readiness.
3. Cancel producers and background loops.
4. Drain bounded in-flight work until deadline.
5. Abort or checkpoint remaining work according to semantics.
6. Flush telemetry and close pools/resources.
7. Exit with an observable result.

Use `CancellationToken` or an explicit channel/tree appropriate to the application. Cancellation is cooperative: loops and I/O must reach cancellation points. Test every wait path.

## Channels and backpressure

- Prefer bounded channels for work and data.
- Define send behavior at capacity: wait with deadline, reject, shed, coalesce, or spill through an explicit durable queue.
- Avoid cloning receivers/senders without understanding shutdown and fairness.
- Close channels deliberately so consumers can finish.
- Record queue depth and oldest age with bounded metric labels.

A semaphore around an already-created task per item does not bound task allocation. Admit before spawning or use a fixed worker set/stream concurrency combinator with a bound.

## Blocking and CPU work

Do not block executor worker threads with synchronous filesystem/network calls, locks held for long work, CPU-heavy loops, compression, parsing, or foreign calls.

`spawn_blocking` moves work to a blocking pool, but:

- Work may not be cancellable once started.
- The pool can create many threads for blocking I/O.
- CPU work still needs a semaphore/queue sized for the machine.
- Shutdown may wait for blocking work.

For cancellable or isolated heavy work, use chunked cooperative computation, a dedicated bounded thread pool, a worker process, or a job system.

## Locks and shared state

- Do not hold a standard lock across `.await`.
- Use an async mutex only when the protected operation must await while maintaining exclusivity.
- Keep critical sections small and define lock order.
- Prefer ownership by one task plus bounded messages for complex mutable state.
- Treat `Arc<Mutex<_>>` as a design with contention and failure semantics, not a default.

Use atomics only with a stated memory-ordering proof. Relaxed ordering is not safe merely because the value is numeric.

## Axum and Tower

In Axum:

- Extractors validate transport shape; convert into authorized domain commands.
- Handlers remain thin and carry request cancellation/deadline.
- Map application errors into responses; Tower services generally express operational failure through readiness and response mapping.
- Recheck authorization at resource use.
- Bound body, decompression, multipart, headers, and response streaming.

Tower middleware order changes semantics. Reason about the actual stack for:

- Request ID and tracing.
- Authentication and authorization.
- Body/timeout limits.
- Concurrency limit and load shedding.
- Retry and circuit behavior.
- Response mapping and redaction.

Readiness, concurrency limiting, timeout, buffering, and load shedding interact. A buffer can move overload rather than solve it.

## HTTP clients

Build a long-lived client with:

- DNS/connect/TLS/response-header/total deadlines as supported.
- Bounded response and decompression size.
- Explicit redirect count and per-hop validation.
- Proxy trust policy.
- TLS roots, minimums, identity, and certificate rotation.
- Connection-pool limits and idle behavior.
- Retry only for classified transient failures and idempotent/fenced operations.
- SSRF controls that validate scheme, host, port, DNS results, redirects, and private/link-local/metadata ranges.

Do not hold a permit across an unrelated wait or retry backoff.

## WebSocket and streaming

- Authenticate the connection and reauthorize each privileged message/resource.
- Bound message size, rate, queue, subscriptions, and fan-out.
- Define slow-consumer policy.
- Propagate close and cancellation both directions.
- Heartbeat and idle timeout must not amplify load.
- Resume/replay uses authenticated cursor/state and deduplication.

## Deterministic tests

- Use Tokio time control for timeout/backoff logic where supported.
- Test cancellation before start, during I/O, while queueing, and during shutdown.
- Test full/closed channels and task panic.
- Use Loom for small modeled synchronization components where its model applies.
- Run load and soak tests for scheduler, queue, memory, and tail latency behavior.
