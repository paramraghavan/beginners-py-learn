# Performance in Python: Measure, Then Improve

How to find out why a program is slow, and what usually helps.
**Requires Python 3.11 or later.** Every example runs on its own.

| You are | Read |
|---|---|
| New to Python | Sections 1 and 3 |
| Fixing a slow program | In order: [measure](#2-measure), then [the usual fixes](#3-the-usual-fixes) |
| Preparing for an interview | Sections 3, 5 and [9](#9-explain-it-aloud), and [Big-O](python_algorithms_interview.md#1-big-o-in-one-table) |

## Contents

1. [The order that works](#1-the-order-that-works)
2. [Measure](#2-measure)
3. [The usual fixes](#3-the-usual-fixes)
4. [Large tables](#4-large-tables)
5. [Speed or memory?](#5-speed-or-memory)
6. [Use less memory](#6-use-less-memory)
7. [Check before you finish](#7-check-before-you-finish)
8. [Practice](#8-practice)
9. [Explain it aloud](#9-explain-it-aloud)

---

## 1. The order that works

1. **Is it a problem?** A report that takes 2 seconds, once a day, is fine.
2. **Measure.** The slow part is often not where you think.
3. **Do less:** one query instead of 1,000. Don't repeat work.
4. **Use a better data structure or algorithm.**
5. **Use a library** written for the job: NumPy, polars, the database itself.
6. **Do things [at the same time](python_concurrency.md).**
7. **Measure again**, and check that the result is still right.

---

## 2. Measure

```python
import timeit
from time import perf_counter

start = perf_counter()
total = sum(n * n for n in range(200_000))
print("whole block, under 5 s:", perf_counter() - start < 5)

names = [str(n) for n in range(10_000)]
as_set = set(names)
slow = timeit.timeit(lambda: "9999" in names, number=200)      # runs it 200 times
fast = timeit.timeit(lambda: "9999" in as_set, number=200)
print("the set is at least 20 times faster:", slow > 20 * fast)
```

Output:

```text
whole block, under 5 s: True
the set is at least 20 times faster: True
```

### Find the slow part: a profiler

```python
import cProfile
import pstats


def load():
    return [str(n) for n in range(50_000)]


def count(items):
    return sum(items.count(items[n]) for n in range(20))       # the slow part


def main():
    return count(load())


with cProfile.Profile() as profile:
    main()

stats = pstats.Stats(profile)
slowest = max(stats.stats.items(), key=lambda entry: entry[1][2])      # the most time of its own
print("most time in:", slowest[0][2])
```

Output:

```text
most time in: <method 'count' of 'list' objects>
```

Usually, you start it from the terminal:

```bash
python -m cProfile -s cumtime app.py        # tottime: without the functions it calls
```

| Tool | Good for |
|---|---|
| `timeit` | Comparing two small pieces of code |
| `cProfile` | Which **function** is slow |
| `tracemalloc` | Where the **memory** goes |
| `py-spy` (install) | A program that is already running |

**Watch out:** measure with real sizes. With 10 items, everything is fast. And a profiler makes small functions look slower than they are.

---

## 3. The usual fixes

| Slow | Better | Why |
|---|---|---|
| `x in big_list`, in a loop | `x in big_set` | A list looks at every item |
| `items.pop(0)`, `items.insert(0, x)` | `deque` | A list moves every item |
| `text += part`, many times | `"".join(parts)` | Each `+=` may copy the text |
| Sorting to find the smallest | `min(items)`, `heapq.nsmallest(3, items)` | You don't need the rest |
| A loop in a loop, to find pairs | A dictionary | n steps instead of n² |
| The same calculation again | [`@cache`](python_decorators_context_managers.md#5-remember-results-with-cache) | Pay once |
| One query for each row | One query for all rows, or `executemany` | Each trip to the server costs time |
| `re.search(pattern, …)` a million times | `re.compile` once, or a string method | Less to look up |
| A Python loop over millions of numbers | NumPy or polars | The loop runs in C |

```python
from timeit import timeit

orders = [{"id": n, "customer": n % 3_000} for n in range(3_000)]
customers = [{"id": n, "name": f"C{n}"} for n in range(3_000)]


def slow():
    return [next(c["name"] for c in customers if c["id"] == o["customer"]) for o in orders]


def fast():
    by_id = {c["id"]: c["name"] for c in customers}        # one pass to prepare
    return [by_id[o["customer"]] for o in orders]          # then direct


assert slow() == fast()                                    # the same result?
print("at least 20 times faster:", timeit(slow, number=1) > 20 * timeit(fast, number=1))
```

Output:

```text
at least 20 times faster: True
```

---

## 4. Large tables

```python
import numpy as np          # python -m pip install numpy

prices = np.array([4.0, 6.0, 5.0])
print(prices * 1.2, prices[prices > 4.5].sum())      # no loop in Python
```

Output:

```text
[4.8 7.2 6. ] 11.0
```

**Watch out:** a `for` loop over a NumPy array or a pandas table is often **slower** than one over a list. Work with the whole column at once.

---

## 5. Speed or memory?

Often, you pay for speed with memory: a set next to the list, a cache, an index. Ask how large it can get.

| | Time | Memory |
|---|---|---|
| Compare every pair | n² | Almost none |
| Remember what you saw, in a set | n | n |
| Sort first, then look at neighbors | n log n | Almost none, with `items.sort()` |

---

## 6. Use less memory

```python
import tracemalloc

tracemalloc.start()
total = sum([n * n for n in range(300_000)])       # makes the whole list first
with_list = tracemalloc.get_traced_memory()[1]

tracemalloc.reset_peak()
total = sum(n * n for n in range(300_000))         # one item at a time
with_generator = tracemalloc.get_traced_memory()[1]
print("the list needs at least 20 times more:", with_list > 20 * with_generator)
tracemalloc.stop()
```

Output:

```text
the list needs at least 20 times more: True
```

- Read a file [line by line](python_files_data.md#6-large-files).
- Use a [generator](python_iterators_generators.md#4-generators) when you need the data once.
- For millions of small objects, use `@dataclass(slots=True)`, or columns in NumPy or polars.
- Give every cache a maximum size.

---

## 7. Check before you finish

- Do you have a number from before, and one from after?
- Is the result still the same? Keep the slow version in a test for a while.
- Is the code still easy to read? If not, is the gain worth it?
- Did you try it with ten times as much data?

---

## 8. Practice

Make each one faster, without changing the result:

1. `common = [x for x in a if x in b]` (two long lists)
2. `while queue: job = queue.pop(0); …`
3. `has_repeats = any(items.count(x) > 1 for x in items)`

<details>
<summary>Answers</summary>

```python
from collections import deque

a, b = [3, 1, 2, 3], [3, 2]
in_b = set(b)                               # outside the comprehension: only once
print([x for x in a if x in in_b])

jobs = deque(["first", "second"])
while jobs:
    print(jobs.popleft())

items = ["x", "y", "x"]
print(len(set(items)) < len(items))
```

Output:

```text
[3, 2, 3]
first
second
True
```

The items must be hashable for a set.

</details>

---

## 9. Explain it aloud

<details>
<summary>A program is slow. What do you do first?</summary>

Measure with real data and a profiler. Then improve the part that takes the most time: do less work, use a better data structure, or use a library. Then measure again.

</details>

<details>
<summary>Why is searching a set faster than searching a list?</summary>

A list compares item by item. A set calculates a hash and goes straight to the place. That is O(1) on average, instead of O(n).

</details>

<details>
<summary>Is a list comprehension faster than a loop with <code>append</code>?</summary>

A little, but choose it because it is easy to read. A better algorithm gains far more.

</details>

---

More: [Big-O in depth](big_o_notation.md)

Docs: [timeit](https://docs.python.org/3/library/timeit.html) · [profilers](https://docs.python.org/3/library/profile.html) · [tracemalloc](https://docs.python.org/3/library/tracemalloc.html)

Next: [Algorithms for interviews](python_algorithms_interview.md) · Back to [Start here](START_HERE.md)
