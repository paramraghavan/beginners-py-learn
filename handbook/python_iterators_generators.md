# Comprehensions, Iterators and Generators in Python

How to build collections in one line, and how to work through data that doesn't fit in memory.
**Requires Python 3.11 or later.** Every example runs on its own.

| You are | Read |
|---|---|
| New to Python | [Section 1](#1-comprehensions). Come back for the rest after a small project |
| Looking something up | [Which one?](#2-which-one-should-i-use) and [itertools](#5-itertools-ready-made-loops) |
| Preparing for an interview | Sections [3](#3-what-a-for-loop-really-does), [4](#4-generators) and [8](#8-explain-it-aloud) |

## Contents

1. [Comprehensions](#1-comprehensions)
2. [Which one should I use?](#2-which-one-should-i-use)
3. [What a `for` loop really does](#3-what-a-for-loop-really-does)
4. [Generators](#4-generators)
5. [`itertools`: ready-made loops](#5-itertools-ready-made-loops)
6. [Check before you finish](#6-check-before-you-finish)
7. [Practice](#7-practice)
8. [Explain it aloud](#8-explain-it-aloud)

---

## 1. Comprehensions

```python
prices = {"tea": 2, "cake": 6, "soup": 5}
words = ["fig", "pear", "Fig", "plum"]

print([w.upper() for w in words if len(w) == 4])            # list
print({w.lower() for w in words} == {"fig", "pear", "plum"})  # set: no repeats
print({name: p * 2 for name, p in prices.items() if p > 2})  # dictionary
print(["cheap" if p < 5 else "dear" for p in prices.values()])  # choose a value for each item

rows = [[1, 2], [3, 4]]
print([n for row in rows for n in row])                     # read the for parts left to right
print([[row[i] for row in rows] for i in range(2)])         # a list of lists
```

Output:

```text
['PEAR', 'PLUM']
True
{'cake': 12, 'soup': 10}
['cheap', 'dear', 'dear']
[1, 2, 3, 4]
[[1, 3], [2, 4]]
```

Read it as: **give me this**, **for each item**, **if this is true**.

An `if` at the **end** leaves items out. An `if … else` at the **start** chooses a value.

Use a normal loop when you need more than two `for` or `if` parts, a `try`, or a `print`.

---

## 2. Which one should I use?

| You need | Use |
|---|---|
| The items more than once, `len()`, or a position | A list: `[…]` |
| To go through them once | A generator expression: `(…)` |
| Only a sum, a maximum, or "is there one?" | `sum(…)`, `max(…)`, `any(…)`, `all(…)` with a generator inside |
| Several steps, or a large file | A generator function with `yield` |
| Combinations, groups or pieces | `itertools` |

```python
import sys

as_list = [n * n for n in range(1_000_000)]
lazy = (n * n for n in range(1_000_000))
print(sys.getsizeof(as_list) > 8_000_000, sys.getsizeof(lazy) < 1_000)

print(sum(lazy))
print(sum(lazy))                                  # empty: a generator works only once
print(any(n > 5 for n in range(1_000_000)))       # stops at the first match
```

Output:

```text
True True
333332833333500000
0
True
```

---

## 3. What a `for` loop really does

| Word | Means |
|---|---|
| **Iterable** | You can loop over it: a list, a string, a file. `iter(x)` gives an iterator |
| **Iterator** | It gives the next item with `next(x)`, and remembers its place |

```python
letters = iter("ab")                 # what for does first
print(next(letters), next(letters))
print(next(letters, "nothing left")) # without the second value: StopIteration

numbers = [1, 2, 3]
print(iter(numbers) is iter(numbers))    # a list gives a new iterator each time

pairs = zip("ab", [1, 2])                # zip, map, filter and files are iterators
print(list(pairs), list(pairs))          # the second time, nothing is left
```

Output:

```text
a b
nothing left
False
[('a', 1), ('b', 2)] []
```

To make your own class work in a `for` loop, write `__iter__` as a generator:

```python
class Countdown:
    def __init__(self, start):
        self.start = start

    def __iter__(self):
        n = self.start
        while n > 0:
            yield n
            n -= 1


launch = Countdown(3)
print(list(launch), list(launch), max(launch))       # works every time
```

Output:

```text
[3, 2, 1] [3, 2, 1] 3
```

---

## 4. Generators

A function with `yield` is a **generator**. It gives a result and pauses. It goes on when someone asks for the next one.

```python
def numbers():
    print("start")
    yield 1
    print("again")
    yield 2


work = numbers()             # nothing runs yet
print("created")
for n in work:
    print("got", n)
```

Output:

```text
created
start
got 1
again
got 2
```

### Build a pipeline

Each step takes items from the step before. Only one item is in memory at a time:

```python
def lines(text):
    for line in text.splitlines():
        yield line.strip()


def without_comments(items):
    return (item for item in items if item and not item.startswith("#"))


def as_numbers(items):
    for item in items:
        yield float(item)


text = """# prices
2.50

4
"""
print(sum(as_numbers(without_comments(lines(text)))))
```

Output:

```text
6.5
```

### Pass on from another generator

```python
def flatten(items):
    for item in items:
        if isinstance(item, list):
            yield from flatten(item)
        else:
            yield item


print(list(flatten([1, [2, [3, 4]], 5])))
```

Output:

```text
[1, 2, 3, 4, 5]
```

**Watch out:**

- An error appears when you **loop**, not when you call the function. Check the arguments in a normal function that returns the generator.
- `list(generator)` loads everything. That loses the advantage.
- A generator that holds a file open closes it only when it ends. Use it completely, or call `.close()`.

---

## 5. `itertools`: ready-made loops

```python
from itertools import (accumulate, chain, combinations, count, islice, pairwise,
                       permutations, product, zip_longest)

print(list(chain([1, 2], [3])))                         # one after the other
print(list(islice(count(10, 5), 3)))                    # the first 3 of an endless series
print(list(pairwise([1, 4, 9])))                        # neighbors
print(list(accumulate([1, 2, 3, 4])))                   # running total
print(list(combinations("abc", 2)))                     # order doesn't matter
print(len(list(permutations("abc"))), list(product([0, 1], repeat=2)))
print(list(zip_longest([1, 2], ["a"], fillvalue="-")))
```

Output:

```text
[1, 2, 3]
[10, 15, 20]
[(1, 4), (4, 9)]
[1, 3, 6, 10]
[('a', 'b'), ('a', 'c'), ('b', 'c')]
6 [(0, 0), (0, 1), (1, 0), (1, 1)]
[(1, 'a'), (2, '-')]
```

### Cut into pieces

`itertools.batched(items, 3)` does this in Python 3.12 or later. For 3.11:

```python
from itertools import islice


def in_batches(items, size):
    items = iter(items)
    while batch := list(islice(items, size)):
        yield batch


print(list(in_batches(range(7), 3)))
```

Output:

```text
[[0, 1, 2], [3, 4, 5], [6]]
```

### Group neighbors

**Watch out:** `groupby` groups only items **next to each other**. Sort by the same key first:

```python
from itertools import groupby

words = ["fig", "plum", "fir", "pea"]
print([(key, list(group)) for key, group in groupby(words, key=lambda w: w[0])])

words.sort()
print([(key, list(group)) for key, group in groupby(words, key=lambda w: w[0])])
```

Output:

```text
[('f', ['fig']), ('p', ['plum']), ('f', ['fir']), ('p', ['pea'])]
[('f', ['fig', 'fir']), ('p', ['pea', 'plum'])]
```

If you don't want to sort, use [`defaultdict(list)`](python_collections.md#8-ready-made-helpers).

---

## 6. Check before you finish

- Can you read the comprehension aloud in one breath? If not, use a loop.
- Do you go through a generator, `zip` or `map` twice? Make a list first.
- Is the list only used by `sum`, `any` or `max`? Remove the `[ ]`.
- Is the data sorted before `groupby`?

---

## 7. Practice

1. From `["3", "x", "10", ""]`, make a list of the whole numbers.
2. Write `first_match(items, test)`: it returns the first item that passes the test, or `None`. No loop needed.
3. Write a generator `fibonacci()` that never ends, and print the first 8 numbers.
4. Write `windows(items, size)`: for `[1, 2, 3, 4]` and 3 it gives `(1, 2, 3)` and `(2, 3, 4)`. It must also work for a generator.

<details>
<summary>Answers</summary>

```python
from collections import deque
from itertools import islice


def first_match(items, test):
    return next((item for item in items if test(item)), None)


def fibonacci():
    a, b = 0, 1
    while True:
        yield a
        a, b = b, a + b


def windows(items, size):
    window = deque(maxlen=size)          # drops the oldest item by itself
    for item in items:
        window.append(item)
        if len(window) == size:
            yield tuple(window)


print([int(text) for text in ["3", "x", "10", ""] if text.isdecimal()])
print(first_match([4, 15, 8], lambda n: n > 10), first_match([], bool))
print(list(islice(fibonacci(), 8)))
print(list(windows((n for n in [1, 2, 3, 4]), 3)))
```

Output:

```text
[3, 10]
15 None
[0, 1, 1, 2, 3, 5, 8, 13]
[(1, 2, 3), (2, 3, 4)]
```

</details>

---

## 8. Explain it aloud

<details>
<summary>What is the difference between an iterable and an iterator?</summary>

You can loop over an iterable, and it can give a new iterator each time. An iterator gives items one by one with `next()`, remembers its place, and is used up at the end.

</details>

<details>
<summary>What is the difference between <code>return</code> and <code>yield</code>?</summary>

`return` ends the function with one result. `yield` gives a result and pauses, and the function continues from there. Calling a function with `yield` runs nothing yet.

</details>

<details>
<summary>When is a generator the wrong choice?</summary>

When you need the data twice, its length, a position, or sorting. Then you need a list.

</details>

---

Docs: [comprehensions](https://docs.python.org/3/tutorial/datastructures.html#list-comprehensions) · [generators](https://docs.python.org/3/howto/functional.html#generators) · [itertools](https://docs.python.org/3/library/itertools.html)

Next: [Classes](python_oop.md) · Back to [Start here](START_HERE.md)
