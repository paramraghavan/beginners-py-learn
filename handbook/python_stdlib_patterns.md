# Design Patterns Built Into Python's Standard Library

Python's standard library already implements many classic design patterns. This guide shows each one twice:

1. **Use it:** how to use the standard library version in everyday code.
2. **Build it:** a small version written from scratch, so you can see how the pattern works inside.

You should almost always use the standard library version in real code. The "build it" versions are for understanding, and they make great interview answers ("how does `@cache` work?").

**Requires Python 3.10 or later.** Every example runs on its own. Companion to [Python Design Patterns](python_design_patterns.md) and [Object-Oriented Programming in Python 3](python_oop.md).

## Contents

| Module | Tool | Pattern |
|---|---|---|
| `functools` | [`wraps`](#11-wraps-the-decorator-pattern) | Decorator |
| | [`cache` / `lru_cache`](#12-cache-and-lru_cache-memoization) | Memoization (caching proxy) |
| | [`cached_property`](#13-cached_property-lazy-loading) | Lazy loading (virtual proxy) |
| | [`singledispatch`](#14-singledispatch-type-based-dispatch) | Visitor / type-based dispatch |
| | [`partial`](#15-partial-pre-configured-commands) | Command / pre-configured strategy |
| `contextlib` | [`contextmanager`](#21-contextmanager-the-context-manager-pattern) | Context manager (resource cleanup) |
| | [`ExitStack`](#22-exitstack-a-variable-number-of-resources) | Managing many resources at once |
| | [`suppress`, `nullcontext`](#23-suppress-and-nullcontext) | Error filter, Null Object |
| `itertools` | [iterator protocol](#31-the-iterator-protocol) | Iterator |
| | [`chain`, `islice`, `batched`](#32-chain-islice-and-batched) | Iterator combinators |
| | [`groupby`, `accumulate`](#33-groupby-and-accumulate) | Lazy data pipelines |
| `abc` | [`ABC`, `abstractmethod`](#41-abc-and-abstractmethod-template-method) | Template Method |
| | [`collections.abc`](#42-collectionsabc-template-method-in-the-standard-library) | Template Method (the library's own) |
| `dataclasses` | [`@dataclass`](#51-dataclass-generated-boilerplate) | Code generation (decorator) |
| | [`replace`](#52-replace-the-prototype-pattern) | Prototype |
| | [Builder + frozen dataclass](#53-a-builder-that-produces-a-frozen-dataclass) | Builder |
| Bonus | [`logging.getLogger`, `json` hooks](#6-bonus-more-patterns-hiding-in-the-standard-library) | Registry, hook methods |

---

# 1. `functools`

## 1.1 `wraps`: the Decorator Pattern

A decorator wraps a function to add behavior. `functools.wraps` copies the original function's name, docstring and other metadata onto the wrapper. Without it, every decorated function shows up as `wrapper` in logs, stack traces and documentation tools.

```python
import functools


def log_calls_without_wraps(func):
    def wrapper(*args, **kwargs):
        print(f"calling {func.__name__}{args}")
        return func(*args, **kwargs)
    return wrapper


def log_calls(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        print(f"calling {func.__name__}{args}")
        result = func(*args, **kwargs)
        print(f"{func.__name__} returned {result!r}")
        return result
    return wrapper


@log_calls_without_wraps
def add(a, b):
    """Add two numbers."""
    return a + b


@log_calls
def multiply(a, b):
    """Multiply two numbers."""
    return a * b


add(2, 3)
multiply(4, 5)
print("Without wraps:", add.__name__, "|", add.__doc__)
print("With wraps:   ", multiply.__name__, "|", multiply.__doc__)
print("Original still reachable:", multiply.__wrapped__(6, 7))
```

Output:

```text
calling add(2, 3)
calling multiply(4, 5)
multiply returned 20
Without wraps: wrapper | None
With wraps:    multiply | Multiply two numbers.
Original still reachable: 42
```

**What `wraps` does inside:** it's itself a decorator that copies `__name__`, `__qualname__`, `__doc__`, `__module__` and `__dict__` from the original, and sets `__wrapped__` to point at it. That's why `multiply.__wrapped__` lets tests call the undecorated function.

## 1.2 `cache` and `lru_cache`: Memoization

**Use it.** `@cache` remembers the result for each set of arguments. `@lru_cache(maxsize=N)` does the same but keeps only the N most recently used results, so memory stays bounded.

```python
from functools import cache, lru_cache


@cache
def fibonacci(n: int) -> int:
    return n if n < 2 else fibonacci(n - 1) + fibonacci(n - 2)


print(fibonacci(80))
print(fibonacci.cache_info())


@lru_cache(maxsize=2)
def lookup(key: str) -> str:
    print(f"  (slow lookup for {key})")
    return key.upper()


for key in ["a", "b", "a", "c", "b"]:
    print(key, "->", lookup(key))
print(lookup.cache_info())
```

Output:

```text
23416728348467685
CacheInfo(hits=78, misses=81, maxsize=None, currsize=81)
  (slow lookup for a)
a -> A
  (slow lookup for b)
b -> B
a -> A
  (slow lookup for c)
c -> C
  (slow lookup for b)
b -> B
CacheInfo(hits=1, misses=4, maxsize=2, currsize=2)
```

Without the cache, `fibonacci(80)` would make more than 10<sup>16</sup> calls. With it, each value is computed once. In the `lru_cache` run, looking up `c` evicted `b` (the least recently used), so the final `b` had to be computed again.

**Build it.** A cache is a dictionary keyed by the arguments. An LRU cache adds an ordering: `OrderedDict` can move an entry to the end when it's used and pop the oldest one from the front.

```python
import functools
from collections import OrderedDict


def my_cache(func):
    results = {}

    @functools.wraps(func)
    def wrapper(*args):
        if args not in results:
            results[args] = func(*args)
        return results[args]

    wrapper.results = results
    return wrapper


def my_lru_cache(maxsize: int):
    def decorator(func):
        results = OrderedDict()

        @functools.wraps(func)
        def wrapper(*args):
            if args in results:
                results.move_to_end(args)          # mark as most recently used
                return results[args]
            value = func(*args)
            results[args] = value
            if len(results) > maxsize:
                evicted, _ = results.popitem(last=False)   # drop least recently used
                print(f"  evicted {evicted}")
            return value

        return wrapper
    return decorator


@my_cache
def slow_square(n):
    print(f"  computing {n}^2")
    return n * n


print(slow_square(4), slow_square(4), slow_square.results)


@my_lru_cache(maxsize=2)
def lookup(key):
    return key.upper()


for key in ["a", "b", "a", "c", "b"]:
    print(key, "->", lookup(key))
```

Output:

```text
  computing 4^2
16 16 {(4,): 16}
a -> A
b -> B
a -> A
  evicted ('b',)
c -> C
  evicted ('a',)
b -> B
```

**Watch out:** arguments must be hashable (no lists or dicts), the cache never expires on its own (`@cache` grows forever), and caching only makes sense for functions that return the same result for the same input. Don't cache a function that reads the current time or a database that changes.

## 1.3 `cached_property`: Lazy Loading

**Use it.** `@cached_property` runs a method the first time the attribute is accessed, then stores the result on the instance. Later accesses don't call the method at all.

```python
from functools import cached_property


class Dataset:
    def __init__(self, path: str):
        self.path = path

    @cached_property
    def rows(self) -> list[int]:
        print(f"loading {self.path}...")
        return [3, 1, 4, 1, 5]


ds = Dataset("sales.csv")
print("created, nothing loaded")
print(sum(ds.rows), max(ds.rows))
del ds.rows            # invalidate: next access reloads
print(len(ds.rows))
```

Output:

```text
created, nothing loaded
loading sales.csv...
14 5
loading sales.csv...
5
```

**Build it.** `cached_property` is a **descriptor**: an object stored on the class that controls what happens when you access the attribute on an instance. The trick is that after the first call it saves the value into the instance's own `__dict__` under the same name. Python checks the instance dictionary before this kind of descriptor, so the method is never called again.

```python
class my_cached_property:
    def __init__(self, func):
        self.func = func
        self.__doc__ = func.__doc__

    def __set_name__(self, owner, name):      # Python tells us the attribute name
        self.name = name

    def __get__(self, instance, owner=None):
        if instance is None:                  # accessed on the class itself
            return self
        value = self.func(instance)
        instance.__dict__[self.name] = value  # from now on, this wins
        return value


class Dataset:
    def __init__(self, path):
        self.path = path

    @my_cached_property
    def rows(self):
        print(f"loading {self.path}...")
        return [3, 1, 4, 1, 5]


ds = Dataset("sales.csv")
print(ds.rows)
print(ds.rows)
print("stored on the instance:", ds.__dict__)
```

Output:

```text
loading sales.csv...
[3, 1, 4, 1, 5]
[3, 1, 4, 1, 5]
stored on the instance: {'path': 'sales.csv', 'rows': [3, 1, 4, 1, 5]}
```

## 1.4 `singledispatch`: Type-Based Dispatch

**Use it.** `@singledispatch` picks which implementation to run based on the **type of the first argument**. It replaces long `isinstance` chains, and new types can be added later without editing the original function. This is Python's lightweight answer to the classic Visitor pattern.

```python
from datetime import date
from decimal import Decimal
from functools import singledispatch


@singledispatch
def describe(value) -> str:
    return f"something else: {value!r}"


@describe.register
def _(value: int) -> str:
    return f"integer {value}"


@describe.register
def _(value: Decimal) -> str:
    return f"exact decimal {value}"


@describe.register
def _(value: date) -> str:
    return f"date {value:%d %b %Y}"


@describe.register
def _(value: list) -> str:
    return "list of: " + ", ".join(describe(v) for v in value)


print(describe(42))
print(describe(True))        # bool is a subclass of int
print(describe([Decimal("9.99"), date(2026, 12, 10), "text"]))
```

Output:

```text
integer 42
integer True
list of: exact decimal 9.99, date 10 Dec 2026, something else: 'text'
```

Notice `describe(True)` used the `int` version, because `bool` is a subclass of `int`.

**Build it.** Keep a registry from type to function. To find the right function, walk the argument type's **MRO** (its class, then its parents in order) and use the first registered match. That's how subclasses inherit their parent's implementation.

```python
import functools


def my_singledispatch(default_func):
    registry = {object: default_func}

    def register(cls):
        def decorator(func):
            registry[cls] = func
            return func
        return decorator

    @functools.wraps(default_func)
    def dispatcher(arg, *args, **kwargs):
        for cls in type(arg).__mro__:          # e.g. bool -> int -> object
            if cls in registry:
                return registry[cls](arg, *args, **kwargs)

    dispatcher.register = register
    return dispatcher


@my_singledispatch
def describe(value):
    return f"something else: {value!r}"


@describe.register(int)
def _(value):
    return f"integer {value}"


@describe.register(str)
def _(value):
    return f"string of length {len(value)}"


print(describe(42), "|", describe(True), "|", describe("hello"), "|", describe(3.5))
print("bool MRO:", [c.__name__ for c in bool.__mro__])
```

Output:

```text
integer 42 | integer True | string of length 5 | something else: 3.5
bool MRO: ['bool', 'int', 'object']
```

The real `singledispatch` adds type-annotation support, caching of lookups, and handling for abstract base classes, but the core idea is exactly this.

## 1.5 `partial`: Pre-Configured Commands

**Use it.** `partial` fixes some arguments of a function now and returns a new function that takes the rest later. It's an easy way to create **command objects** (actions to run later) or **pre-configured strategies**.

```python
from functools import partial


def send(channel: str, message: str, urgent: bool = False) -> str:
    return f"[{channel}{' URGENT' if urgent else ''}] {message}"


page_oncall = partial(send, "pagerduty", urgent=True)   # pre-configured strategy
post_to_team = partial(send, "slack")

print(page_oncall("database down"))
print(post_to_team("deploy finished"))

# A queue of commands to run later
jobs = [
    partial(send, "email", "report ready"),
    partial(print, "cleaning temp files"),
    partial(sorted, [3, 1, 2], reverse=True),
]
for job in jobs:
    print("ran ->", job())

print(page_oncall.func.__name__, page_oncall.args, page_oncall.keywords)
```

Output:

```text
[pagerduty URGENT] database down
[slack] deploy finished
ran -> [email] report ready
cleaning temp files
ran -> None
ran -> [3, 2, 1]
send ('pagerduty',) {'urgent': True}
```

**Build it.** A partial is a function that remembers some arguments and combines them with the ones passed later.

```python
def my_partial(func, *fixed_args, **fixed_kwargs):
    def wrapper(*args, **kwargs):
        return func(*fixed_args, *args, **{**fixed_kwargs, **kwargs})
    return wrapper


def power(base, exponent):
    return base ** exponent


square = my_partial(power, exponent=2)
two_to_the = my_partial(power, 2)

print(square(9), two_to_the(10))
print(square(3, exponent=3))      # later keywords override earlier ones
```

Output:

```text
81 1024
27
```

The variable `fixed_args` lives on inside `wrapper` after `my_partial` returns; that's called a **closure**. The real `partial` is written in C and also exposes `.func`, `.args` and `.keywords` for inspection.

---

# 2. `contextlib`

## 2.1 `contextmanager`: the Context Manager Pattern

**Use it.** `@contextmanager` turns a generator function into a context manager for use with `with`. Code before `yield` is setup; code after it is cleanup. Put the cleanup in `finally` so it runs even if the block raises an error.

```python
import time
from contextlib import contextmanager


@contextmanager
def timer(label: str):
    start = time.perf_counter()
    try:
        yield
    finally:
        elapsed = time.perf_counter() - start
        print(f"{label} finished in under a second: {elapsed < 1}")


@contextmanager
def temporary_setting(settings: dict, key: str, value):
    old = settings[key]
    settings[key] = value
    try:
        yield settings
    finally:
        settings[key] = old              # always restored


config = {"debug": False}
with timer("block"):
    with temporary_setting(config, "debug", True):
        print("inside:", config)
print("after:", config)

try:
    with temporary_setting(config, "debug", True):
        raise RuntimeError("boom")
except RuntimeError:
    print("after error:", config)
```

Output:

```text
inside: {'debug': True}
block finished in under a second: True
after: {'debug': False}
after error: {'debug': False}
```

**Build it.** A context manager is any object with `__enter__` and `__exit__`. To make one from a generator: `__enter__` runs the generator up to its `yield`. `__exit__` resumes it, either normally or by throwing the exception from the `with` block **into** the generator at the `yield`, so the generator's own `try/finally` runs.

```python
import functools


class GeneratorContextManager:
    def __init__(self, gen):
        self.gen = gen

    def __enter__(self):
        return next(self.gen)                    # run up to `yield`

    def __exit__(self, exc_type, exc, tb):
        if exc_type is None:
            try:
                next(self.gen)                   # run the cleanup after `yield`
            except StopIteration:
                return False
            raise RuntimeError("generator didn't stop")
        try:
            self.gen.throw(exc)                  # raise the error at the `yield`
        except StopIteration:
            return True                          # generator handled the error
        except BaseException as raised:
            if raised is exc:
                return False                     # let the original error propagate
            raise
        raise RuntimeError("generator didn't stop after throw()")


def my_contextmanager(func):
    @functools.wraps(func)
    def helper(*args, **kwargs):
        return GeneratorContextManager(func(*args, **kwargs))
    return helper


@my_contextmanager
def resource(name):
    print(f"open {name}")
    try:
        yield name.upper()
    finally:
        print(f"close {name}")


with resource("db") as handle:
    print("using", handle)

try:
    with resource("file"):
        raise ValueError("bad data")
except ValueError as error:
    print("propagated:", error)
```

Output:

```text
open db
using DB
close db
open file
close file
propagated: bad data
```

## 2.2 `ExitStack`: a Variable Number of Resources

**Use it.** `with a, b:` works when you know the resources in advance. When the number is only known at runtime (open every file in a list, connect to N databases), use `ExitStack`. It closes everything in **reverse order**, even if opening one of them fails halfway.

```python
from contextlib import ExitStack, contextmanager


@contextmanager
def connection(name: str):
    if name == "broken":
        raise ConnectionError(f"can't connect to {name}")
    print(f"connect {name}")
    try:
        yield name
    finally:
        print(f"disconnect {name}")


def query_all(names):
    with ExitStack() as stack:
        conns = [stack.enter_context(connection(n)) for n in names]
        stack.callback(print, "callbacks run too")   # register any cleanup function
        print("querying", conns)


query_all(["east", "west", "south"])
print("---")
try:
    query_all(["east", "broken", "west"])
except ConnectionError as error:
    print("failed:", error)
```

Output:

```text
connect east
connect west
connect south
querying ['east', 'west', 'south']
callbacks run too
disconnect south
disconnect west
disconnect east
---
connect east
disconnect east
failed: can't connect to broken
```

In the second run, `east` was still disconnected properly even though `broken` failed, and `west` was never opened.

## 2.3 `suppress` and `nullcontext`

**Use it.** `suppress(SomeError)` ignores one specific error type. It's cleaner than `try/except/pass`. `nullcontext()` is a context manager that does nothing: the **Null Object pattern** for `with` statements.

```python
import os
import threading
from contextlib import nullcontext, suppress

with suppress(FileNotFoundError):
    os.remove("file_that_does_not_exist.tmp")
print("no crash, missing file ignored")


def process(items, lock=None):
    with lock or nullcontext():       # same code whether locking is needed or not
        return sum(items)


print(process([1, 2, 3]))
print(process([1, 2, 3], lock=threading.Lock()))
```

Output:

```text
no crash, missing file ignored
6
6
```

**Build it.** Both are tiny classes. Returning `True` from `__exit__` tells Python the exception was handled; that's the whole trick behind `suppress`.

```python
class my_suppress:
    def __init__(self, *exceptions):
        self.exceptions = exceptions

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return exc_type is not None and issubclass(exc_type, self.exceptions)


class my_nullcontext:
    def __init__(self, value=None):
        self.value = value

    def __enter__(self):
        return self.value

    def __exit__(self, *exc_info):
        return False


with my_suppress(KeyError):
    {}["missing"]
print("KeyError suppressed")

try:
    with my_suppress(KeyError):
        1 / 0
except ZeroDivisionError:
    print("other errors still propagate")

with my_nullcontext("value") as v:
    print("nullcontext gave:", v)
```

Output:

```text
KeyError suppressed
other errors still propagate
nullcontext gave: value
```

**Watch out:** only suppress errors you've thought about. `suppress(Exception)` hides real bugs.

---

# 3. `itertools`: the Iterator Pattern

## 3.1 The Iterator Protocol

The Iterator pattern lets you walk through items one at a time without knowing how they're stored. Python builds it into the language: an **iterable** has `__iter__`, and an **iterator** has `__next__`, which raises `StopIteration` when it's done. Every `for` loop uses this.

**Build it** as a class, then the easy way with a generator:

```python
class Countdown:
    """Iterator written by hand."""

    def __init__(self, start: int):
        self.current = start

    def __iter__(self):
        return self

    def __next__(self) -> int:
        if self.current <= 0:
            raise StopIteration
        self.current -= 1
        return self.current + 1


def countdown(start: int):
    """The same iterator as a generator: Python writes __iter__/__next__ for you."""
    while start > 0:
        yield start
        start -= 1


print(list(Countdown(3)), list(countdown(3)))

# What a for loop does under the hood:
it = iter(countdown(2))
print(next(it), next(it))
try:
    next(it)
except StopIteration:
    print("StopIteration ends the loop")
```

Output:

```text
[3, 2, 1] [3, 2, 1]
2 1
StopIteration ends the loop
```

## 3.2 `chain`, `islice` and `batched`

**Use it.** `itertools` provides building blocks that combine iterators **lazily**: nothing is computed until you ask for the next item, so they work on huge or even infinite streams.

```python
from itertools import chain, count, islice

try:
    from itertools import batched          # Python 3.12+
except ImportError:
    def batched(iterable, n):              # fallback for 3.10/3.11
        it = iter(iterable)
        while chunk := tuple(islice(it, n)):
            yield chunk

january, february = ["a.csv", "b.csv"], ["c.csv"]
print(list(chain(january, february)))           # join iterables

evens = (n for n in count() if n % 2 == 0)      # infinite stream!
print(list(islice(evens, 5)))                   # take only the first 5

for batch in batched(range(1, 8), 3):           # e.g. insert rows 3 at a time
    print("batch:", batch)
```

Output:

```text
['a.csv', 'b.csv', 'c.csv']
[0, 2, 4, 6, 8]
batch: (1, 2, 3)
batch: (4, 5, 6)
batch: (7,)
```

**Build it.** Each of these is just a few lines of generator code:

```python
def my_chain(*iterables):
    for iterable in iterables:
        yield from iterable


def my_islice(iterable, stop):
    for i, item in enumerate(iterable):
        if i >= stop:
            return
        yield item


def my_count(start=0):
    while True:
        yield start
        start += 1


def my_batched(iterable, n):
    batch = []
    for item in iterable:
        batch.append(item)
        if len(batch) == n:
            yield tuple(batch)
            batch = []
    if batch:
        yield tuple(batch)


print(list(my_chain("ab", [1, 2])))
print(list(my_islice(my_count(10), 3)))
print(list(my_batched(range(1, 8), 3)))
```

Output:

```text
['a', 'b', 1, 2]
[10, 11, 12]
[(1, 2, 3), (4, 5, 6), (7,)]
```

## 3.3 `groupby` and `accumulate`

**Use it.** `groupby` groups **consecutive** items with the same key, so sort by that key first. `accumulate` produces running totals (or running max, product, and so on).

```python
from itertools import accumulate, groupby
from operator import itemgetter

sales = [
    {"region": "east", "amount": 100},
    {"region": "west", "amount": 50},
    {"region": "east", "amount": 25},
    {"region": "west", "amount": 75},
]

sales.sort(key=itemgetter("region"))               # groupby needs sorted input
for region, rows in groupby(sales, key=itemgetter("region")):
    print(region, sum(r["amount"] for r in rows))

daily = [10, 20, 5, 40]
print("running total:", list(accumulate(daily)))
print("running max:  ", list(accumulate(daily, max)))
```

Output:

```text
east 125
west 125
running total: [10, 30, 35, 75]
running max:   [10, 20, 20, 40]
```

**Build it.** `accumulate` is a loop that remembers the last result:

```python
import operator


def my_accumulate(iterable, func=operator.add):
    it = iter(iterable)
    try:
        total = next(it)
    except StopIteration:
        return
    yield total
    for item in it:
        total = func(total, item)
        yield total


print(list(my_accumulate([10, 20, 5, 40])))
print(list(my_accumulate([10, 20, 5, 40], max)))
```

Output:

```text
[10, 30, 35, 75]
[10, 20, 20, 40]
```

---

# 4. `abc`: the Template Method Pattern

## 4.1 `ABC` and `abstractmethod`: Template Method

**Use it.** The Template Method pattern puts the fixed **order of steps** in a base class and leaves individual steps to subclasses. `abc.ABC` with `@abstractmethod` enforces that subclasses implement the required steps: you can't even create an object until they do. Optional **hook** methods have a default that subclasses may override.

```python
from abc import ABC, abstractmethod


class Report(ABC):
    def generate(self) -> str:                 # the template: fixed order
        parts = [self.header(), self.body()]
        if self.include_footer():              # hook: optional step
            parts.append("-- end of report --")
        return "\n".join(parts)

    @abstractmethod
    def header(self) -> str: ...

    @abstractmethod
    def body(self) -> str: ...

    def include_footer(self) -> bool:          # hook with a default
        return True


class SalesReport(Report):
    def header(self):
        return "SALES"

    def body(self):
        return "Total: $1,200"


class QuickNote(Report):
    def header(self):
        return "NOTE"

    def body(self):
        return "Deploy at 5pm"

    def include_footer(self):
        return False


print(SalesReport().generate())
print(QuickNote().generate())


class Unfinished(Report):
    def header(self):
        return "?"


try:
    Unfinished()
except TypeError:
    print("TypeError: Unfinished must implement body()")
```

Output:

```text
SALES
Total: $1,200
-- end of report --
NOTE
Deploy at 5pm
TypeError: Unfinished must implement body()
```

## 4.2 `collections.abc`: Template Method in the Standard Library

This is the standard library using the Template Method pattern on itself. Subclass `collections.abc.Mapping`, implement just **three** methods, and you get `get`, `keys`, `items`, `values`, `in`, `==` and more for free. They're all written in terms of your three methods.

```python
from collections.abc import Mapping


class CaseInsensitiveConfig(Mapping):
    """Read-only config with case-insensitive keys. We write 3 methods; Mapping adds the rest."""

    def __init__(self, data: dict):
        self._data = {key.lower(): value for key, value in data.items()}

    def __getitem__(self, key: str):
        return self._data[key.lower()]

    def __iter__(self):
        return iter(self._data)

    def __len__(self) -> int:
        return len(self._data)


cfg = CaseInsensitiveConfig({"DB_HOST": "localhost", "Port": 5432})
print(cfg["db_host"], cfg["PORT"])
print(cfg.get("missing", "default"), "port" in cfg, "Db_Host" in cfg)
print(list(cfg.keys()), list(cfg.items()))
print(cfg == {"db_host": "localhost", "port": 5432})
print(isinstance(cfg, Mapping))
```

Output:

```text
localhost 5432
default True True
['db_host', 'port'] [('db_host', 'localhost'), ('port', 5432)]
True
True
```

The same idea works for `Sequence`, `MutableMapping`, `Set` and `Iterator` in `collections.abc`: implement the core methods, inherit the rest.

**Build it.** Here's a stripped-down version of what `Mapping` does: concrete methods written entirely in terms of abstract ones.

```python
from abc import ABC, abstractmethod


class MyMapping(ABC):
    @abstractmethod
    def __getitem__(self, key): ...

    @abstractmethod
    def __iter__(self): ...

    @abstractmethod
    def __len__(self): ...

    # Concrete methods built on the abstract ones above
    def get(self, key, default=None):
        try:
            return self[key]
        except KeyError:
            return default

    def __contains__(self, key):
        try:
            self[key]
            return True
        except KeyError:
            return False

    def keys(self):
        return list(iter(self))

    def items(self):
        return [(key, self[key]) for key in self]


class Squares(MyMapping):
    """Maps 0..n-1 to their squares without storing anything."""

    def __init__(self, n):
        self.n = n

    def __getitem__(self, key):
        if not (isinstance(key, int) and 0 <= key < self.n):
            raise KeyError(key)
        return key * key

    def __iter__(self):
        return iter(range(self.n))

    def __len__(self):
        return self.n


sq = Squares(4)
print(sq[3], sq.get(10, "n/a"), 2 in sq, len(sq), sq.items())
```

Output:

```text
9 n/a True 4 [(0, 0), (1, 1), (2, 4), (3, 9)]
```

---

# 5. `dataclasses`

## 5.1 `@dataclass`: Generated Boilerplate

**Use it.** `@dataclass` is a class decorator that **generates code**. From type-annotated fields it writes `__init__`, `__repr__` and `__eq__` (plus ordering, hashing and slots if you ask).

```python
from dataclasses import dataclass, field, fields


@dataclass
class Job:
    name: str
    retries: int = 3
    tags: list[str] = field(default_factory=list)


job = Job("nightly_load", tags=["finance"])
print(job)
print(job == Job("nightly_load", 3, ["finance"]))
print([f.name for f in fields(Job)])
```

Output:

```text
Job(name='nightly_load', retries=3, tags=['finance'])
True
['name', 'retries', 'tags']
```

**Build it.** A simplified version: read the class's annotations, then attach generated `__init__`, `__repr__` and `__eq__` methods. That's the decorator pattern applied to a whole class.

```python
import inspect


def my_dataclass(cls):
    names = list(inspect.get_annotations(cls))
    defaults = {n: cls.__dict__[n] for n in names if n in cls.__dict__}

    def __init__(self, *args, **kwargs):
        values = dict(zip(names, args))
        values.update(kwargs)
        for name in names:
            if name in values:
                setattr(self, name, values[name])
            elif name in defaults:
                setattr(self, name, defaults[name])
            else:
                raise TypeError(f"missing required argument: {name!r}")

    def __repr__(self):
        inner = ", ".join(f"{n}={getattr(self, n)!r}" for n in names)
        return f"{cls.__name__}({inner})"

    def __eq__(self, other):
        if other.__class__ is not self.__class__:
            return NotImplemented
        return all(getattr(self, n) == getattr(other, n) for n in names)

    cls.__init__, cls.__repr__, cls.__eq__ = __init__, __repr__, __eq__
    return cls


@my_dataclass
class Point:
    x: int
    y: int = 0


print(Point(1, 2), Point(5), Point(1, 2) == Point(1, 2))
try:
    Point()
except TypeError as error:
    print("TypeError:", error)
```

Output:

```text
Point(x=1, y=2) Point(x=5, y=0) True
TypeError: missing required argument: 'x'
```

The real `@dataclass` generates source code and compiles it (for speed), handles `field()` options, inheritance, `__post_init__`, frozen classes and more. But "inspect the fields, attach generated methods" is the core.

## 5.2 `replace`: the Prototype Pattern

The **Prototype** pattern creates new objects by copying an existing one and changing a few fields. With frozen (immutable) dataclasses, `dataclasses.replace` does exactly that, and the original is untouched.

```python
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class JobConfig:
    name: str
    env: str = "dev"
    executors: int = 2
    retries: int = 1


base = JobConfig("orders_etl")
staging = replace(base, env="staging")
prod = replace(base, env="prod", executors=20, retries=3)

for cfg in (base, staging, prod):
    print(cfg)
```

Output:

```text
JobConfig(name='orders_etl', env='dev', executors=2, retries=1)
JobConfig(name='orders_etl', env='staging', executors=2, retries=1)
JobConfig(name='orders_etl', env='prod', executors=20, retries=3)
```

For ordinary mutable objects, `copy.copy()` and `copy.deepcopy()` are the standard library's general Prototype tools.

## 5.3 A Builder That Produces a Frozen Dataclass

The dataclass covers simple construction. A **Builder** is worth adding when settings arrive step by step and need to be **validated together** at the end. A clean combination is a mutable builder that produces an **immutable** dataclass.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class SparkJob:
    name: str
    executors: int
    memory_gb: int
    conf: tuple[tuple[str, str], ...]


class SparkJobBuilder:
    def __init__(self, name: str):
        self._name = name
        self._executors = 2
        self._memory_gb = 4
        self._conf: dict[str, str] = {}

    def executors(self, n: int) -> "SparkJobBuilder":
        self._executors = n
        return self

    def memory(self, gb: int) -> "SparkJobBuilder":
        self._memory_gb = gb
        return self

    def conf(self, key: str, value: str) -> "SparkJobBuilder":
        self._conf[key] = value
        return self

    def build(self) -> SparkJob:
        total = self._executors * self._memory_gb
        if total > 512:                                   # cross-field validation
            raise ValueError(f"requests {total} GB, cluster limit is 512 GB")
        return SparkJob(self._name, self._executors, self._memory_gb,
                        tuple(sorted(self._conf.items())))


job = (
    SparkJobBuilder("daily_orders")
    .executors(10)
    .memory(16)
    .conf("spark.sql.shuffle.partitions", "400")
    .build()
)
print(job)

try:
    SparkJobBuilder("too_big").executors(100).memory(32).build()
except ValueError as error:
    print("ValueError:", error)
```

Output:

```text
SparkJob(name='daily_orders', executors=10, memory_gb=16, conf=(('spark.sql.shuffle.partitions', '400'),))
ValueError: requests 3200 GB, cluster limit is 512 GB
```

---

# 6. Bonus: More Patterns Hiding in the Standard Library

**Registry: `logging.getLogger`.** Asking for the same logger name always returns the same object, and names with dots form a hierarchy. That's why you can configure logging once at startup and every module's `getLogger(__name__)` picks it up.

**Hook methods: `json.JSONEncoder.default`.** The encoder handles the standard types and calls `default()` for anything it doesn't know. Override that one hook to teach it new types.

```python
import json
import logging
from datetime import date
from decimal import Decimal

parent = logging.getLogger("etl")
a = logging.getLogger("etl.ingest")
b = logging.getLogger("etl.ingest")
print("same logger object:", a is b)
print("parent of etl.ingest:", a.parent.name, "| parent of etl:", parent.parent.name)


class AppEncoder(json.JSONEncoder):
    def default(self, obj):                 # hook: called only for unknown types
        if isinstance(obj, (date, Decimal)):
            return str(obj)
        return super().default(obj)         # still raises TypeError for others


print(json.dumps({"day": date(2026, 12, 10), "amount": Decimal("19.99")}, cls=AppEncoder))
```

Output:

```text
same logger object: True
parent of etl.ingest: etl | parent of etl: root
{"day": "2026-12-10", "amount": "19.99"}
```

## Summary Table

| Pattern | Standard library | How it works inside |
|---|---|---|
| Decorator | `functools.wraps` | Wrapper function plus copied metadata and `__wrapped__` |
| Memoization | `functools.cache`, `lru_cache` | Dict keyed by arguments; `OrderedDict` for LRU eviction |
| Lazy loading | `functools.cached_property` | Descriptor that stores the result in the instance `__dict__` |
| Visitor / dispatch | `functools.singledispatch` | Type → function registry, looked up along the MRO |
| Command | `functools.partial` | Closure that remembers some arguments |
| Context manager | `contextlib.contextmanager` | `__enter__` runs to `yield`; `__exit__` resumes or throws into the generator |
| Many resources | `contextlib.ExitStack` | A stack of exit callbacks, run in reverse |
| Null Object | `contextlib.nullcontext` | `__enter__`/`__exit__` that do nothing |
| Iterator | `iter`/`next`, generators, `itertools` | `__iter__` + `__next__` + `StopIteration` |
| Template Method | `abc.ABC`, `collections.abc` | Concrete methods written in terms of abstract ones |
| Code generation | `dataclasses.dataclass` | Class decorator that inspects fields and attaches methods |
| Prototype | `dataclasses.replace`, `copy` | Copy, then change selected fields |
| Registry | `logging.getLogger` | Dict of name → logger, with a dotted hierarchy |
| Hook method | `json.JSONEncoder.default` | Base class calls an overridable method for special cases |
