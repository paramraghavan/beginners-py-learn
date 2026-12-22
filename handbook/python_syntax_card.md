# Python Syntax on One Page

For people who know the ideas and forgot the spelling. Every block runs.
**Requires Python 3.11 or later.** Newer syntax is marked.

## Contents

1. [Values and text](#1-values-and-text)
2. [Collections](#2-collections)
3. [Decisions and loops](#3-decisions-and-loops)
4. [Comprehensions and generators](#4-comprehensions-and-generators)
5. [Functions](#5-functions)
6. [Classes](#6-classes)
7. [Errors, `with` and decorators](#7-errors-with-and-decorators)
8. [Files, dates and more](#8-files-dates-and-more)
9. [Type hints](#9-type-hints)
10. [At the same time](#10-at-the-same-time)
11. [New in recent versions](#11-new-in-recent-versions)

---

## 1. Values and text

```python
import math
from decimal import Decimal

n, big, x, ok, nothing = 7, 1_000_000, 2.5, True, None
print(n // 2, n % 2, n ** 2, -n // 2, divmod(n, 2), abs(-n), round(x))
print(int("42"), float("2.5"), str(42), int("ff", 16), bin(5), hex(255))
print(math.isclose(0.1 + 0.2, 0.3), Decimal("0.1") + Decimal("0.2"))

s = "Hello, World"
print(s[0], s[-1], s[:5], s[7:], s[::-1], len(s))
print(s.lower(), s.replace("l", "L", 1), s.split(", "), s.find("W"), "World" in s)
print(" a ".strip(), "-".join(["a", "b"]), "7".zfill(3), "a.py".removesuffix(".py"))
print(f"{x:.2f} {big:,} {0.25:.0%} {n:03d} {s:>14} {n=} {s!r}")
```

Output:

```text
3 1 49 -4 (3, 1) 7 2
42 2.5 42 255 0b101 0xff
True 0.3
H d Hello World dlroW ,olleH 12
hello, world HeLlo, World ['Hello', 'World'] 7 True
a a-b 007 a
2.50 1,000,000 25% 007   Hello, World n=7 'Hello, World'
```

---

## 2. Collections

```python
from collections import Counter, defaultdict, deque

a = [3, 1, 2]
a.append(4); a.extend([5]); a.insert(0, 9); a.remove(9)
print(a.pop(), a.pop(0), a, a.index(2), 2 in a, sorted(a, reverse=True))
first, *rest = [1, 2, 3]
print(first, rest, [*rest, *a], (5,), min(a), max(a), sum(a))

d = {"tea": 2, "cake": 6}
d["pie"] = 5
d.update(tea=3)
print(d["tea"], d.get("milk", 0), d.pop("pie"), "tea" in d, list(d), {**d, "x": 1} == d | {"x": 1})
print(sorted(d.items(), key=lambda pair: pair[1], reverse=True), max(d, key=d.get))

s, t = {1, 2, 3}, {3, 4}
print(s & t, s | t, s - t, s ^ t, {3} <= s, set())

print(Counter("banana").most_common(1))
groups = defaultdict(list)
groups["b"].append("bus")
q = deque([1, 2], maxlen=3)
q.appendleft(0); q.append(3)
print(dict(groups), q)
```

Output:

```text
5 3 [1, 2, 4] 1 True [4, 2, 1]
1 [2, 3] [2, 3, 1, 2, 4] (5,) 1 4 7
3 0 5 True ['tea', 'cake'] True
[('cake', 6), ('tea', 3)] cake
{3} {1, 2, 3, 4} {1, 2} {1, 2, 4} True set()
[('a', 3)]
{'b': ['bus']} deque([1, 2, 3], maxlen=3)
```

---

## 3. Decisions and loops

```python
n = 5
if n > 10:
    print("large")
elif 3 < n <= 10 and not n == 7:
    print("medium")
else:
    print("small")
print("even" if n % 2 == 0 else "odd", None or "default")

for i, (name, score) in enumerate(zip(["Mia", "Raj"], [9, 7], strict=True), start=1):
    if score < 8:
        continue
    print(i, name, score)

while n > 0:
    n -= 2
    if n == 1:
        break
else:
    print("only without break")

match {"type": "move", "to": [3, 4]}:
    case {"type": "move", "to": [x, y]} if x > 0:
        print("move", x, y)
    case str() | int():
        print("simple")
    case _:
        print("other")

if (length := len("hello")) > 3:
    print(length)
```

Output:

```text
medium
odd default
1 Mia 9
move 3 4
5
```

---

## 4. Comprehensions and generators

```python
print([n * n for n in range(5) if n % 2], {n % 3 for n in range(5)}, {n: n * n for n in range(3)})
print([x for row in [[1, 2], [3]] for x in row], sum(n for n in range(4)))
print(any(n > 2 for n in [1, 3]), all([]), next((n for n in [1, 3] if n > 5), None))


def countdown(n):
    while n:
        yield n
        n -= 1


print(list(countdown(3)), [*countdown(2)])
```

Output:

```text
[1, 9] {0, 1, 2} {0: 0, 1: 1, 2: 4}
[1, 2, 3] 6
True True None
[3, 2, 1] [2, 1]
```

---

## 5. Functions

```python
from functools import cache, partial


def f(a, /, b, *args, c=1, **kwargs):
    """a: by position only. c: by name only."""
    return a, b, args, c, kwargs


print(f(1, 2, 3, c=4, d=5), f(*[1, 2], **{"c": 3}))


def add(item, items=None):
    items = [] if items is None else items
    items.append(item)
    return items


@cache
def fib(n: int) -> int:
    return n if n < 2 else fib(n - 1) + fib(n - 2)


def counter():
    n = 0

    def step():
        nonlocal n
        n += 1
        return n
    return step


step = counter()
step()
print(add(1), fib(50), step(), (lambda x: x + 1)(1), partial(int, base=2)("101"))
```

Output:

```text
(1, 2, (3,), 4, {'d': 5}) (1, 2, (), 3, {})
[1] 12586269025 2 2 5
```

---

## 6. Classes

```python
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum


class Shape(ABC):
    count = 0                                  # shared by all

    def __init__(self, name):
        self.name = name                       # for each object
        Shape.count += 1

    @abstractmethod
    def area(self): ...

    def __repr__(self):
        return f"{type(self).__name__}({self.name!r})"


class Square(Shape):
    def __init__(self, side):
        super().__init__("square")
        self.side = side

    def area(self):
        return self.side ** 2

    @property
    def edge(self):
        return self.side * 4

    @classmethod
    def from_text(cls, text):
        return cls(int(text))

    @staticmethod
    def corners():
        return 4


@dataclass(frozen=True, order=True)
class Item:
    price: float
    name: str = field(default="?", compare=False)


class Color(Enum):
    RED = "r"


s = Square.from_text("3")
print(s, s.area(), s.edge, Square.corners(), Shape.count, isinstance(s, Shape))
print(Item(2) < Item(3), Item(2, "tea"), Color("r"), Color.RED.name)
```

Output:

```text
Square('square') 9 12 4 1 True
True Item(price=2, name='tea') Color.RED RED
```

---

## 7. Errors, `with` and decorators

```python
import time
from contextlib import contextmanager, suppress
from functools import wraps


class ShopError(Exception):
    pass


try:
    try:
        int("x")
    except (ValueError, TypeError) as error:
        raise ShopError("bad number") from error
    else:
        print("no error")
    finally:
        print("always")
except ShopError as error:
    print(error, "|", type(error.__cause__).__name__)

with suppress(KeyError):
    {}["a"]


@contextmanager
def section(name):
    print("<", name)
    try:
        yield name
    finally:
        print(">", name)


def timed(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            print(func.__name__, time.perf_counter() - start < 1)
    return wrapper


@timed
def work():
    return "done"


with section("a") as name:
    print(work(), name)
```

Output:

```text
always
bad number | ValueError
< a
work True
done a
> a
```

---

## 8. Files, dates and more

```python
import csv
import json
import re
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

path = Path("data") / "a.txt"
path.parent.mkdir(parents=True, exist_ok=True)
path.write_text("one\ntwo\n", encoding="utf-8")
with open(path, encoding="utf-8") as file:
    print([line.strip() for line in file], path.name, path.suffix, path.exists())

with open("t.csv", "w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=["a", "b"])
    writer.writeheader()
    writer.writerow({"a": 1, "b": 2})
with open("t.csv", encoding="utf-8", newline="") as file:
    print(list(csv.DictReader(file)))

print(json.loads(json.dumps({"a": [1, None, True]})))

day = date(2026, 7, 1)
print(day + timedelta(days=30), f"{day:%d %b %Y}", (date(2026, 12, 25) - day).days)
print(datetime.strptime("01/07/2026 14:30", "%d/%m/%Y %H:%M"), datetime.now(UTC).tzinfo)

print(re.findall(r"\d+", "a1b22"), re.sub(r"\s+", " ", "a   b"), re.fullmatch(r"\w+", "ab!"))
match = re.search(r"(?P<key>\w+)=(\d+)", "size=12")
print(match["key"], match[2])
```

Output:

```text
['one', 'two'] a.txt .txt True
[{'a': '1', 'b': '2'}]
{'a': [1, None, True]}
2026-07-31 01 Jul 2026 177
2026-07-01 14:30:00 UTC
['1', '22'] a b None
size 12
```

---

## 9. Type hints

```python
from collections.abc import Callable, Iterable, Iterator
from typing import Any, Literal, Protocol, Self, TypedDict


class Order(TypedDict):
    item: str
    price: float


class HasArea(Protocol):
    def area(self) -> float: ...


class Builder:
    def step(self) -> Self:
        return self


def f(a: int | None, b: list[str], c: dict[str, Any], d: tuple[int, ...],
      e: Callable[[int], str], g: Iterable[int], size: Literal["s", "l"] = "s") -> Iterator[int]:
    yield from g


print(list(f(None, [], {}, (), str, [1, 2])))
```

Output:

```text
[1, 2]
```

---

## 10. At the same time

```python
import asyncio
from concurrent.futures import ThreadPoolExecutor

with ThreadPoolExecutor(max_workers=4) as pool:
    print(list(pool.map(str.upper, ["a", "b"])))


async def job(n):
    await asyncio.sleep(0.01)
    return n * 2


async def main():
    async with asyncio.TaskGroup() as group:
        tasks = [group.create_task(job(n)) for n in (1, 2)]
    print([task.result() for task in tasks])


asyncio.run(main())
```

Output:

```text
['A', 'B']
[2, 4]
```

---

## 11. New in recent versions

| Since | New | Example |
|---|---|---|
| 3.10 | `match`, `X \| None`, `zip(strict=True)` | |
| 3.11 | `tomllib`, `TaskGroup`, `except*`, `Self`, `add_note()`, `StrEnum` | |
| 3.12 | Generics without `TypeVar`, `type`, any quotes inside an f-string, `itertools.batched` | `def first[T](items: list[T]) -> T: ...` |
| 3.13 | Better prompt and colored errors, `copy.replace()` | `copy.replace(item, price=3)` |
| 3.14 | Template strings, hints are worked out only when needed, `except A, B:` without brackets | `t"Hi {name}"` |
| 3.15 | UTF-8 is the default for files, `lazy import`, `frozendict` | `lazy import json` loads it at the first use |

Full lists: [What's new in Python](https://docs.python.org/3/whatsnew/)

---

Longer cards, with SQL, Git and Docker: [Quick reference cards](quick-reference-cards.md) · Back to [Start here](START_HERE.md)
