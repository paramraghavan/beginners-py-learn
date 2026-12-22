# Concurrency in Python: Threads, Processes and asyncio

How to do several things at once, and how to choose the right way.
**Requires Python 3.11 or later.** Every example runs on its own.

| You are | Read |
|---|---|
| New to this | [Which one?](#1-which-one-should-i-use), then [threads](#2-threads-for-waiting) |
| Looking something up | [Jump to a task](#7-jump-to-a-task) |
| Preparing for an interview | Sections [1](#1-which-one-should-i-use), [5](#5-share-data-between-threads) and [10](#10-explain-it-aloud) |

## Contents

1. [Which one should I use?](#1-which-one-should-i-use)
2. [Threads, for waiting](#2-threads-for-waiting)
3. [Processes, for calculating](#3-processes-for-calculating)
4. [asyncio, for very many connections](#4-asyncio-for-very-many-connections)
5. [Share data between threads](#5-share-data-between-threads)
6. [When something goes wrong](#6-when-something-goes-wrong)
7. [Jump to a task](#7-jump-to-a-task)
8. [Check before you finish](#8-check-before-you-finish)
9. [Practice](#9-practice)
10. [Explain it aloud](#10-explain-it-aloud)

---

## 1. Which one should I use?

First ask: **what does the program do while it is slow?**

| It mostly | Use | Why |
|---|---|---|
| **Waits**: up to a few hundred requests, files, queries | `ThreadPoolExecutor` | Simple, and works with every library |
| **Waits**: thousands of connections | `asyncio` | One waiting task costs very little |
| **Calculates** in Python | `ProcessPoolExecutor` | Each process has its own Python, and uses its own processor core |
| Calculates with tables or arrays | NumPy, polars | Fast without threads of your own |
| Is fast enough | Nothing | The simplest code has the fewest bugs |

| | Threads | Processes | asyncio |
|---|---|---|---|
| Runs Python code at the same time | No, because of the [GIL](python_internals.md#5-the-gil) | Yes | No |
| Shares variables | Yes, so you need locks | No: data is copied | Yes, but it changes task only at `await` |
| Cost to start | Small | Large | Very small |
| Needs special libraries | No | No | Yes: `httpx`, `asyncpg` and others |

**Concurrent** means several jobs are in progress. **Parallel** means they run at the same moment.

---

## 2. Threads, for waiting

```python
import time
from concurrent.futures import ThreadPoolExecutor, as_completed


def download(name):
    time.sleep(0.2)                         # stands for a slow server
    if name == "c":
        raise ConnectionError("no reply")
    return name.upper()


start = time.perf_counter()
with ThreadPoolExecutor(max_workers=4) as pool:
    print(list(pool.map(download, ["a", "b", "d", "e"])))       # results in the same order
print("faster than one by one:", time.perf_counter() - start < 0.8)

results, errors = {}, {}
with ThreadPoolExecutor(max_workers=4) as pool:
    jobs = {pool.submit(download, name): name for name in ["a", "b", "c"]}
    for job in as_completed(jobs):                              # whichever ends first
        name = jobs[job]
        try:
            results[name] = job.result(timeout=5)
        except ConnectionError as error:
            errors[name] = str(error)
print(sorted(results.items()), errors)
```

Output:

```text
['A', 'B', 'D', 'E']
faster than one by one: True
[('a', 'A'), ('b', 'B')] {'c': 'no reply'}
```

| Use | When |
|---|---|
| `pool.map` | All jobs are the same, and one error may stop everything |
| `submit` + `as_completed` | You want to handle each error, or show progress |

**Watch out:** an error in a thread appears only when you ask for the result. If you never call `.result()`, you never see it.

---

## 3. Processes, for calculating

```python
from concurrent.futures import ProcessPoolExecutor


def count_primes(limit):
    return sum(all(n % d for d in range(2, int(n ** 0.5) + 1)) for n in range(2, limit))


def main():
    with ProcessPoolExecutor(max_workers=2) as pool:
        print(list(pool.map(count_primes, [1_000, 2_000, 3_000])))


if __name__ == "__main__":        # required
    main()
```

Output:

```text
[168, 303, 430]
```

**Watch out:**

- **Always write `if __name__ == "__main__":`.** On a Mac and on Windows, each new process imports your file. Without this line, it starts new processes again.
- The function and its data must be **picklable**: a normal function at the top level works, a `lambda` doesn't.
- Copying data costs time. Send a file name, not a large table.
- For many tiny jobs, use `chunksize=100` in `map`.
- Python 3.14 no longer copies the running process on Linux by default ("fork"). Code that relied on global variables from the parent must pass them in.

---

## 4. asyncio, for very many connections

`async def` makes a **coroutine**. `await` means "I'm waiting, so let others run".

```python
import asyncio
import time


async def download(name, seconds):
    await asyncio.sleep(seconds)              # not time.sleep!
    return name.upper()


async def main():
    start = time.perf_counter()
    async with asyncio.TaskGroup() as group:             # waits for all of them
        tasks = [group.create_task(download(n, 0.1)) for n in "abc"]
    print([task.result() for task in tasks])
    print("at the same time:", time.perf_counter() - start < 0.3)

    try:
        async with asyncio.timeout(0.05):
            await download("slow", 1)
    except TimeoutError:
        print("too slow")


asyncio.run(main())
```

Output:

```text
['A', 'B', 'C']
at the same time: True
too slow
```

If one task in a `TaskGroup` fails, the others are cancelled, and you get an `ExceptionGroup`. Catch it with `except*`. To keep the good results instead, use `gather(..., return_exceptions=True)`:

```python
import asyncio


async def fetch(name, limit):
    async with limit:                         # at most 2 at the same time
        await asyncio.sleep(0.01)
        if name == "b":
            raise ConnectionError("no reply")
        return name


async def main():
    limit = asyncio.Semaphore(2)
    results = await asyncio.gather(*(fetch(n, limit) for n in "abc"), return_exceptions=True)
    for name, result in zip("abc", results):
        print(name, "failed:" if isinstance(result, Exception) else "ok:", result)


asyncio.run(main())
```

Output:

```text
a ok: a
b failed: no reply
c ok: c
```

**Watch out:**

- **One slow normal call stops everything**: `time.sleep`, `requests.get`, a long loop. Move it away with `await asyncio.to_thread(func, arg)`.
- `download("a")` without `await` runs nothing. Python warns that it "was never awaited".
- Keep the result of `asyncio.create_task(…)` in a variable. Otherwise, Python may remove the task before it ends. A `TaskGroup` does this for you.

---

## 5. Share data between threads

`count += 1` reads, adds and stores. Another thread can run in between, and one of the two additions is lost:

```python
import threading
import time


class Counter:
    def __init__(self):
        self.value = 0
        self.lock = threading.Lock()

    def add_unsafe(self):
        now = self.value
        time.sleep(0)                    # makes the problem easy to see
        self.value = now + 1

    def add(self):
        with self.lock:                  # one thread at a time
            self.add_unsafe()


def run(action):
    threads = [threading.Thread(target=lambda: [action() for _ in range(2_000)]) for _ in range(4)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()


safe = Counter()
run(safe.add)
print("with a lock:", safe.value)

unsafe = Counter()
run(unsafe.add_unsafe)
print("without, some are lost:", unsafe.value < 8_000)
```

Output:

```text
with a lock: 8000
without, some are lost: True
```

From best to last choice:

1. **Don't share.** Return results, and add them up in one place.
2. **Pass data through a `queue.Queue`.** It has the locks inside.
3. **Use a lock**, and always with `with`.

### A queue with workers

```python
import queue
import threading

jobs = queue.Queue(maxsize=10)            # full: put() waits, so memory stays small
results = queue.Queue()
STOP = object()


def worker():
    while (job := jobs.get()) is not STOP:
        try:
            results.put(10 / job)
        except ZeroDivisionError as error:
            results.put(error)            # one bad job must not end the worker


workers = [threading.Thread(target=worker) for _ in range(2)]
for thread in workers:
    thread.start()
for job in [1, 2, 0, 5]:
    jobs.put(job)
for _ in workers:
    jobs.put(STOP)                        # one for each worker
for thread in workers:
    thread.join()

print(sorted(str(results.get()) for _ in range(4)))
```

Output:

```text
['10.0', '2.0', '5.0', 'division by zero']
```

### Two locks: always in the same order

If thread 1 holds lock A and waits for B, and thread 2 holds B and waits for A, both wait forever. This is a **deadlock**. Take the locks in the same order everywhere, or use only one.

More, with 12 complete patterns: [threads and locks guide](python_threading_locks_guide.md)

---

## 6. When something goes wrong

| You see | Likely cause |
|---|---|
| Threads, but not faster | The work is calculation. Use processes |
| Processes, but slower | The jobs are too small, or you copy too much data |
| The program never ends | A worker waits at `queue.get()`: send `STOP`. Or `queue.join()` without `task_done()`. Or a deadlock |
| Endless new processes | No `if __name__ == "__main__":` |
| Results differ from run to run | Shared data without a lock |
| The whole async program stops for a moment | A normal, blocking call inside `async def` |
| Errors 429 or "too many connections" | Too many at once. Lower `max_workers`, or use a `Semaphore` |

To see where a stuck program waits: `python -X faulthandler app.py`, and call `faulthandler.dump_traceback_later(10)` at the start.

---

## 7. Jump to a task

| I want to | Use |
|---|---|
| Call 50 web pages | `ThreadPoolExecutor(max_workers=8)` |
| Resize 1,000 photos | `ProcessPoolExecutor`. Pillow also works well with threads |
| Run a normal function from async code | `await asyncio.to_thread(func, x)` |
| Limit how many run at once | `max_workers`, `asyncio.Semaphore` |
| Stop after some time | `job.result(timeout=5)`, `asyncio.timeout(5)` |
| Tell all threads to stop | `threading.Event` |
| Run something in the background until the program ends | `Thread(target=f, daemon=True)`. It may stop in the middle of a write |

---

## 8. Check before you finish

- Did you measure? Is it really slow, and is it waiting or calculating?
- Does every wait have a timeout?
- Does the program end when a job fails, and do you see the error?
- Is there a limit on how many run at once?
- Is every shared value behind a lock, or in a queue?

---

## 9. Practice

1. You must check 200 web addresses. Which tool do you use, and what do you limit?
2. Turn this into threads: `results = [load(path) for path in paths]`
3. Write `run_all(functions, seconds)`: it runs them in threads, and returns a list with each result, or the error itself.

<details>
<summary>Answers</summary>

1. A thread pool with 10 to 20 workers. Limit the workers, set a timeout for each request, and handle each error alone.

```python
from concurrent.futures import ThreadPoolExecutor


def load(path):
    return path.upper()


with ThreadPoolExecutor(max_workers=4) as pool:
    print(list(pool.map(load, ["a", "b"])))


def run_all(functions, seconds):
    results = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        for job in [pool.submit(function) for function in functions]:
            try:
                results.append(job.result(timeout=seconds))
            except Exception as error:          # the caller gets every error
                results.append(error)
    return results


print(run_all([lambda: 1, lambda: 1 / 0], seconds=2))
```

Output:

```text
['A', 'B']
[1, ZeroDivisionError('division by zero')]
```

Python can't stop a running thread. After a timeout, the `with` block still waits for it to end.

</details>

---

## 10. Explain it aloud

<details>
<summary>Threads, processes or asyncio?</summary>

If the program waits, threads for up to a few hundred jobs and asyncio for thousands. If it calculates, processes, because the GIL lets only one thread run Python code at a time.

</details>

<details>
<summary>If there is a GIL, why do you need locks?</summary>

The GIL protects the interpreter, not your data. `count += 1` is several steps, and Python can change threads between them.

</details>

<details>
<summary>What is a race condition? What is a deadlock?</summary>

A race condition: the result depends on which thread is faster. A deadlock: two threads each hold what the other one needs, so both wait forever.

</details>

<details>
<summary>What does <code>await</code> do?</summary>

It pauses this coroutine until the result is there, and lets the event loop run others. Between two `await`s, nothing else in the loop runs.

</details>

---

Docs: [concurrent.futures](https://docs.python.org/3/library/concurrent.futures.html) · [asyncio](https://docs.python.org/3/library/asyncio.html) · [threading](https://docs.python.org/3/library/threading.html)

Next: [Design patterns](python_design_patterns.md) and [Performance](python_performance.md) · Back to [Start here](START_HERE.md)
