# Async & Concurrency

Concurrency done correctly on modern Python. Verify version-sensitive details (free-threading, subinterpreters, anyio) against python.org / PEPs rather than recall — this area changed a lot in 3.13/3.14.

## Contents
- The concurrency model decision guide
- Structured concurrency with `asyncio.TaskGroup`
- Cancellation, `ExceptionGroup` / `except*`
- Timeouts: `asyncio.timeout`
- Entry points: `asyncio.run` / `Runner`
- Async pitfalls
- Bounding concurrency (`Semaphore`)
- `concurrent.futures` and the asyncio bridge
- anyio: portable structured concurrency
- The GIL, free-threaded Python, subinterpreters
- Async resource management
- Typing async code
- Avoid / Do instead

## The concurrency model decision guide

| Workload | Use | Why |
|---|---|---|
| IO-bound, async-native libs (httpx, asyncpg) | **asyncio** | One thread, thousands of concurrent IO waits, no thread overhead |
| IO-bound, only blocking/sync libs available | **threading** / `ThreadPoolExecutor` | GIL is released during blocking IO, so threads overlap; or wrap with `asyncio.to_thread` |
| CPU-bound on standard CPython | **`ProcessPoolExecutor`** / `multiprocessing` | GIL serializes CPU-bound threads; separate processes give real parallelism |
| CPU-bound, want shared memory, on 3.13t/3.14t | **free-threaded build + threads** | No GIL → threads run Python bytecode in parallel (still experimental-to-new; measure) |
| CPU-bound, want in-process isolation | **`concurrent.futures.InterpreterPoolExecutor`** (3.14+) | Per-worker interpreter/GIL; multi-core execution with explicit data transfer |

Rule of thumb: reach for asyncio for IO concurrency, processes for CPU parallelism on default CPython. Threads are for blocking IO and for driving libraries that have no async API. Don't pick threads for CPU-bound work on the default (GIL) build — you'll get concurrency, not parallelism.

## Structured concurrency with `asyncio.TaskGroup`

Default to `asyncio.TaskGroup` (3.11+) over bare `create_task` or `gather`. The group owns its tasks: it awaits all of them on exit, and if any task raises, it cancels the siblings and propagates. No task can outlive the block or be silently dropped.

```python
import asyncio
import httpx

async def fetch_all(urls: list[str]) -> list[httpx.Response]:
    results: list[httpx.Response] = []
    async with httpx.AsyncClient() as client, asyncio.TaskGroup() as tg:
        tasks = [tg.create_task(client.get(u)) for u in urls]
    return [t.result() for t in tasks]  # all done here; .result() is safe
```

`gather` is still appropriate for fixed, bounded fan-out when ordered results or `return_exceptions=True` are the required contract. By default it propagates the first exception without cancelling other awaitables. Prefer TaskGroup when sibling failure should cancel the group.

## Cancellation, `ExceptionGroup` / `except*`

When a TaskGroup task fails, the others are cancelled and the failures surface as an `ExceptionGroup`. Catch with `except*`, which selects matching members and re-raises the rest.

```python
try:
    async with asyncio.TaskGroup() as tg:
        tg.create_task(may_timeout())
        tg.create_task(may_fail())
except* TimeoutError as eg:
    for exc in eg.exceptions:
        log.warning("timed out: %r", exc)
except* ValueError as eg:
    log.error("bad value(s): %r", eg.exceptions)
```

`CancelledError` is special: it derives from `BaseException`, not `Exception`. Never swallow it. If you must clean up on cancel, catch it, do cleanup, then re-raise:

```python
try:
    await work()
except asyncio.CancelledError:
    await cleanup()
    raise  # mandatory — re-raise so cancellation propagates
```

## Timeouts: `asyncio.timeout`

Prefer the `asyncio.timeout()` context manager (3.11+) over `asyncio.wait_for` — it composes, nests, and cancels the enclosed block cleanly.

```python
async def fetch(url: str) -> bytes:
    async with asyncio.timeout(5):           # absolute deadline also: timeout_at(loop.time()+5)
        return await download(url)
# on expiry the block is cancelled and TimeoutError is raised
```

## Entry points: `asyncio.run` / `Runner`

`asyncio.run(main())` creates a fresh event loop, runs the coroutine, and shuts down async generators and the default executor. Use it once at the top of the program. For several sequential top-level calls sharing one loop, use `asyncio.Runner` (3.11+):

```python
with asyncio.Runner() as runner:
    runner.run(setup())
    runner.run(serve())
```

Never call `asyncio.run` twice in a row when you meant to share state, and never call it from inside a running loop.

## Async pitfalls

- **Forgetting `await`.** `coro()` returns a coroutine object and does nothing; you get a "coroutine was never awaited" warning. Enable warnings and treat them as errors in tests.
- **Blocking the event loop.** A sync call (CPU work, `time.sleep`, `requests.get`, blocking file IO) freezes *all* tasks. Offload it: `await asyncio.to_thread(blocking_fn, arg)`.
- **Fire-and-forget GC.** `asyncio.create_task(x())` without keeping a reference can be garbage-collected mid-flight. Either use a TaskGroup (preferred) or hold a strong reference and discard on done:
  ```python
  _bg: set[asyncio.Task[None]] = set()
  t = asyncio.create_task(x()); _bg.add(t); t.add_done_callback(_bg.discard)
  ```
- **Unbounded concurrency.** Spawning a task per item over a huge iterable exhausts sockets/memory. Bound it (below).
- **Sync-in-async libraries.** Don't call a blocking DB/HTTP client from a coroutine; use the async client, or `to_thread`.

## Bounding concurrency (`Semaphore`)

```python
async def fetch_all(urls: list[str], limit: int = 20) -> list[bytes]:
    sem = asyncio.Semaphore(limit)
    async def one(u: str) -> bytes:
        async with sem:
            return await download(u)
    async with asyncio.TaskGroup() as tg:
        tasks = [tg.create_task(one(u)) for u in urls]
    return [t.result() for t in tasks]
```

The semaphore caps active work but this example still creates one task per URL. For a very large or streaming input, use a fixed worker pool plus a bounded queue, or process bounded batches, so queued tasks cannot exhaust memory.

## `concurrent.futures` and the asyncio bridge

`ThreadPoolExecutor` for blocking IO, `ProcessPoolExecutor` for CPU-bound work. Functions and arguments sent to a process pool must be picklable.

```python
from concurrent.futures import ProcessPoolExecutor

def crunch(n: int) -> int: ...

with ProcessPoolExecutor() as pool:
    results = list(pool.map(crunch, range(1000)))
```

From a coroutine, bridge to an executor with `loop.run_in_executor` (or `asyncio.to_thread`, which targets the default thread executor):

```python
loop = asyncio.get_running_loop()
with ProcessPoolExecutor() as pool:
    result = await loop.run_in_executor(pool, crunch, 10_000)
```

`asyncio.to_thread(fn, *args)` is the simple path for one-off blocking calls; `run_in_executor` lets you target a specific (e.g. process) pool.

## anyio: portable structured concurrency

[anyio](https://anyio.readthedocs.io/) (verified **4.14.2**, 2026-07-12) is a structured-concurrency layer that runs on top of **asyncio or Trio** with one API. Verify the current supported Python range before publishing a library.

```python
import anyio

async def main() -> None:
    async with anyio.create_task_group() as tg:
        tg.start_soon(worker, 1)
        tg.start_soon(worker, 2)
    # group joins here; failure cancels siblings (ExceptionGroup)

async def with_timeout() -> None:
    with anyio.move_on_after(5):   # cancel scope; no exception on expiry
        await slow()
    with anyio.fail_after(5):      # raises TimeoutError on expiry
        await slow()

anyio.run(main)  # backend="asyncio" (default) or "trio"
```

Use anyio when you want backend portability or its cancel-scope ergonomics; use plain `asyncio.TaskGroup` when you're committed to asyncio and don't need Trio.

## The GIL, free-threaded Python, subinterpreters

The **GIL** (Global Interpreter Lock) is a mutex that lets only one thread execute Python bytecode at a time. It makes IO-bound threading useful (the lock is released during blocking IO) but prevents CPU-bound threads from running in parallel on standard CPython.

**Free-threaded ("no-GIL") build** — verify against [PEP 703](https://peps.python.org/pep-0703/) / [PEP 779](https://peps.python.org/pep-0779/):
- **3.13**: free-threaded build introduced as **experimental** (PEP 703).
- **3.14**: with **PEP 779 accepted**, free-threading is an officially supported optional build phase, not the default. Measure single-thread, multi-thread, memory, and extension behavior on the target; no universal overhead applies.
- Making free-threading the **default** is a future phase 3 with **no committed version**.
- Honest caveat: "supported" ≠ "use everywhere." C-extension and library ecosystem support is still maturing; data races become possible in pure-Python code that previously relied on GIL atomicity. Benchmark and test under the `t` build before adopting.

**Subinterpreters** — verify against [PEP 734](https://peps.python.org/pep-0734/):
- Each subinterpreter has its **own GIL**, so they run Python in parallel within one process — lighter isolation than separate processes, heavier than threads.
- **3.14** ships **`concurrent.interpreters`** with `Interpreter` and cross-interpreter queues. **`InterpreterPoolExecutor` lives in `concurrent.futures`**, not `concurrent.interpreters`.
- Practical: combine with free-threading or processes depending on whether you want shared address space. Still new — treat as emerging, not battle-tested.

```python
# Python 3.14+
from concurrent.interpreters import create

interp = create()
interp.exec("print('runs in its own interpreter, own GIL')")
```

Never use the GIL as the synchronization design for a multi-step invariant. Built-ins may provide internal safety for individual operations, but compound read/modify/write behavior still needs a lock, queue, or ownership rule on every build.

## Async resource management

Acquire and release async resources with `async with`. For an object exposing only `aclose()`, wrap it in `contextlib.aclosing`. For async generators, ensure cleanup runs — `aclosing` guarantees the `finally` in the generator executes even on early exit.

```python
import contextlib

async def stream_rows(conn) -> "AsyncIterator[Row]":
    cur = await conn.cursor()
    try:
        async for row in cur:
            yield row
    finally:
        await cur.close()  # runs on exhaustion AND on early break, given aclosing

async def first_n(conn, n: int) -> list[Row]:
    out: list[Row] = []
    async with contextlib.aclosing(stream_rows(conn)) as gen:
        async for row in gen:
            out.append(row)
            if len(out) >= n:
                break  # aclosing drives the generator's finally
    return out
```

Define your own async context managers with `contextlib.asynccontextmanager` or `__aenter__` / `__aexit__`.

## Typing async code

- A coroutine function is annotated by its **awaited result**: `async def f() -> int`; callers receive an awaitable whose result is `int`.
- Annotate parameters that accept any awaitable as `Awaitable[T]`, not `Coroutine`.
- Async generators are `AsyncIterator[T]` (or `AsyncGenerator[T, None]`); async iterables are `AsyncIterable[T]`.

```python
from collections.abc import Awaitable, AsyncIterator

async def gather_first(aws: list[Awaitable[int]]) -> int:
    return min(await asyncio.gather(*aws))

async def counter(stop: int) -> AsyncIterator[int]:
    for i in range(stop):
        yield i
        await asyncio.sleep(0)
```

Import these from `collections.abc`, not the deprecated `typing` aliases.

## Avoid / Do instead

| Avoid | Do instead |
|---|---|
| `gather` for fan-out with failure handling | `asyncio.TaskGroup` — cancels siblings, no orphaned tasks |
| Bare `create_task` without keeping a reference | TaskGroup, or hold a strong ref + `add_done_callback(discard)` |
| Blocking call (`requests`, `time.sleep`, CPU) in a coroutine | `await asyncio.to_thread(...)` / `run_in_executor` |
| Threads for CPU-bound work on default CPython | `ProcessPoolExecutor`, subinterpreters, or the free-threaded build |
| `asyncio.wait_for` for deadlines | `async with asyncio.timeout(...)` |
| Swallowing `CancelledError` | Catch only to clean up, then `raise` |
| Assuming the GIL makes operations atomic | Use locks; measure on the `t` build before relying on it |
| Unbounded task-per-item fan-out | Admit before task creation or use a bounded queue with a fixed worker set; a semaphore inside already-created tasks does not bound task allocation |
| `typing.AsyncIterator` / `typing.Coroutine` | `collections.abc` equivalents |
| Calling `asyncio.run()` inside a running loop | `await` the coroutine; use `Runner` for multiple top-level runs |
