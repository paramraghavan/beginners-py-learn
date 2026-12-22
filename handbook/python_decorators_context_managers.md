# Decorators and Context Managers in Python

Two ways to wrap extra work around your code: `@something` above a function, and `with something:` around a block.
**Requires Python 3.11 or later.** Every example runs on its own.

| You are | Read |
|---|---|
| New to these | First [closures](python_functions.md#6-closures), then this page in order |
| Looking something up | [Ready-made ones](#1-use-the-ready-made-ones-first) and the [templates](#4-a-decorator-with-options) |
| Preparing for an interview | Sections [2](#2-how-a-decorator-works), [6](#6-how-with-works) and [10](#10-explain-it-aloud) |

## Contents

1. [Use the ready-made ones first](#1-use-the-ready-made-ones-first)
2. [How a decorator works](#2-how-a-decorator-works)
3. [Useful examples](#3-useful-examples)
4. [A decorator with options](#4-a-decorator-with-options)
5. [Remember results with `cache`](#5-remember-results-with-cache)
6. [How `with` works](#6-how-with-works)
7. [The short way: `@contextmanager`](#7-the-short-way-contextmanager)
8. [Check before you finish](#8-check-before-you-finish)
9. [Practice](#9-practice)
10. [Explain it aloud](#10-explain-it-aloud)

---

## 1. Use the ready-made ones first

| You want to | Write |
|---|---|
| Remember results | `@functools.cache`, `@functools.lru_cache(maxsize=1000)` |
| Compute a value once for each object | `@functools.cached_property` |
| Read a method like a value | `@property` |
| Another way to create an object | `@classmethod` |
| Get `__init__`, `__repr__` and `==` | `@dataclass` |
| Choose a version by type | `@functools.singledispatch` |
| Close something at the end | `with contextlib.closing(x):` |
| Ignore one kind of error | `with contextlib.suppress(FileNotFoundError):` |
| Catch what is printed | `with contextlib.redirect_stdout(buffer):` |
| A folder that deletes itself | `with tempfile.TemporaryDirectory() as folder:` |

Decorator or context manager? Use a **decorator** for a whole function, every time. Use **`with`** for a part of a function.

---

## 2. How a decorator works

A decorator is a function that takes a function and returns one. `@loud` above `def greet` means `greet = loud(greet)`.

```python
from functools import wraps


def loud(func):
    @wraps(func)                             # keep the name and docstring of func
    def wrapper(*args, **kwargs):            # accept any arguments
        result = func(*args, **kwargs)
        return result.upper()                # don't forget to return
    return wrapper


@loud
def greet(name):
    """Say hello."""
    return f"hello {name}"


print(greet("Mia"))
print(greet.__name__, "-", greet.__doc__)
```

Output:

```text
HELLO MIA
greet - Say hello.
```

The code in `loud` runs **once**, when Python reads the `def`. The code in `wrapper` runs on **every call**.

---

## 3. Useful examples

```python
import time
from functools import wraps


def timed(func):
    """Print how long each call takes."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:                                  # also after an error
            seconds = time.perf_counter() - start
            print(f"{func.__name__} took less than 1 s: {seconds < 1}")
    return wrapper


HANDLERS = {}


def handles(kind):
    """Register a function. It returns the function unchanged."""
    def register(func):
        HANDLERS[kind] = func
        return func
    return register


@timed
def add(a, b):
    return a + b


@handles("order")
def on_order(data):
    return f"order {data}"


print(add(2, 3))
print(HANDLERS["order"](7))
```

Output:

```text
add took less than 1 s: True
5
order 7
```

### Two decorators

The one nearest to the function wraps first. The top one runs first:

```python
def tag(name):
    def decorate(func):
        def wrapper():
            return f"<{name}>{func()}</{name}>"
        return wrapper
    return decorate


@tag("b")
@tag("i")
def text():
    return "hi"


print(text())
```

Output:

```text
<b><i>hi</i></b>
```

---

## 4. A decorator with options

`@retry(tries=3)` needs one more level: a function that takes the options and returns the decorator.

```python
import time
from functools import wraps


def retry(*, tries=3, wait=0.01, on=(ConnectionError,)):
    def decorate(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, tries + 1):
                try:
                    return func(*args, **kwargs)
                except on as error:
                    if attempt == tries:
                        raise
                    print(f"try {attempt}: {error}")
                    time.sleep(wait * 2 ** (attempt - 1))
        return wrapper
    return decorate


calls = 0


@retry(tries=3)
def download():
    global calls
    calls += 1
    if calls < 3:
        raise ConnectionError("busy")
    return "data"


print(download())
```

Output:

```text
try 1: busy
try 2: busy
data
```

**Watch out:** write the brackets, `@retry()`, even without options. And repeat only what is safe to do twice.

---

## 5. Remember results with `cache`

```python
from functools import cache, lru_cache


@cache
def ways(steps):
    """How many ways are there to climb, 1 or 2 steps at a time?"""
    return 1 if steps <= 1 else ways(steps - 1) + ways(steps - 2)


print(ways(80), ways.cache_info().misses)      # 81 calculations, not billions


@lru_cache(maxsize=2)                          # keeps only the last 2
def load(name):
    print("loading", name)
    return name.upper()


load("a"), load("a"), load("b"), load("c"), load("a")
```

Output:

```text
37889062373143906 81
loading a
loading b
loading c
loading a
```

**Watch out:**

- The arguments must be hashable: a tuple works, a list doesn't.
- Every caller gets the **same object**. If the result is a list and someone changes it, everyone sees the change.
- `@cache` never forgets, so it can fill the memory. Use `lru_cache(maxsize=…)` in a program that runs for days.
- On a method, the cache also keeps `self` alive. Use `cached_property`, or cache a function outside the class.
- Don't cache what changes, such as the time or a price from a server.

---

## 6. How `with` works

```python
class Door:
    def __enter__(self):
        print("open")
        return self                      # this is what "as" gives you

    def __exit__(self, kind, error, traceback):
        print("close, error:", kind.__name__ if kind else None)
        return False                     # False: pass the error on

    def walk(self):
        print("walk")


with Door() as door:
    door.walk()

try:
    with Door():
        raise ValueError("stuck")
except ValueError as error:
    print("caught", error)
```

Output:

```text
open
walk
close, error: None
open
close, error: ValueError
caught stuck
```

`__exit__` **always** runs: at the end, after an error, and after `return`. If it returns `True`, the error disappears. Do that only on purpose.

---

## 7. The short way: `@contextmanager`

Write a generator with **one** `yield`. Before it: set up. After it: clean up, in a `finally`.

```python
import os
from contextlib import contextmanager


@contextmanager
def environment(name, value):
    """Set an environment variable for a short time."""
    before = os.environ.get(name)
    os.environ[name] = value
    try:
        yield value
    finally:                                 # without this, an error skips the clean-up
        if before is None:
            del os.environ[name]
        else:
            os.environ[name] = before


with environment("SHOP_MODE", "test"):
    print(os.environ["SHOP_MODE"])
print(os.environ.get("SHOP_MODE"))
```

Output:

```text
test
None
```

Several at once, closed in the opposite order:

```python
from contextlib import contextmanager, suppress


@contextmanager
def step(name):
    print("start", name)
    try:
        yield
    finally:
        print("end", name)


with step("outer"), step("inner"):
    print("work")

with suppress(ZeroDivisionError):
    print(1 / 0)
print("still running")
```

Output:

```text
start outer
start inner
work
end inner
end outer
still running
```

---

## 8. Check before you finish

- Does the decorator use `@wraps(func)`?
- Does `wrapper` take `*args, **kwargs`, and **return** the result?
- Is there a `try … finally` around the `yield`?
- Does `__exit__` return `True` only when you want to hide the error?
- Would a plain function call be easier to read? Then use that.

---

## 9. Practice

1. Write `@log_calls`: it prints the function's name and arguments before each call.
2. Write `@limit(times=2)`: after that many calls, it raises a `RuntimeError`.
3. Write a context manager `timer()` that prints when the block ends, even after an error.

<details>
<summary>Answers</summary>

```python
import time
from contextlib import contextmanager
from functools import wraps


def log_calls(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print("calling", func.__name__, args, kwargs)
        return func(*args, **kwargs)
    return wrapper


def limit(*, times):
    def decorate(func):
        used = 0

        @wraps(func)
        def wrapper(*args, **kwargs):
            nonlocal used
            if used >= times:
                raise RuntimeError(f"{func.__name__}: only {times} calls allowed")
            used += 1
            return func(*args, **kwargs)
        return wrapper
    return decorate


@contextmanager
def timer(name):
    start = time.perf_counter()
    try:
        yield
    finally:
        print(name, "done, fast:", time.perf_counter() - start < 1)


@log_calls
@limit(times=2)
def hello(name):
    return f"hello {name}"


print(hello("Mia"))
print(hello(name="Raj"))
try:
    hello("Lee")
except RuntimeError as error:
    print(error)

with timer("sum"):
    sum(range(1000))
```

Output:

```text
calling hello ('Mia',) {}
hello Mia
calling hello () {'name': 'Raj'}
hello Raj
calling hello ('Lee',) {}
hello: only 2 calls allowed
sum done, fast: True
```

</details>

---

## 10. Explain it aloud

<details>
<summary>What is a decorator?</summary>

A function that takes a function and returns a new one, usually with extra work before or after. `@d` above `def f` means `f = d(f)`.

</details>

<details>
<summary>Why use <code>functools.wraps</code>?</summary>

Without it, the decorated function has the name and docstring of the wrapper. That confuses `help()`, logs and debuggers.

</details>

<details>
<summary>What does <code>__exit__</code> receive, and what does its result mean?</summary>

The error's type, the error and the traceback, or three times `None`. A true result hides the error. A false one passes it on.

</details>

<details>
<summary>Why does <code>@contextmanager</code> need <code>try … finally</code>?</summary>

An error in the `with` block appears at the `yield`. Without `finally`, the clean-up after `yield` never runs.

</details>

---

More: [patterns in the standard library](python_stdlib_patterns.md), with versions from scratch · [the Decorator pattern](python_design_patterns.md)

Docs: [functools](https://docs.python.org/3/library/functools.html) · [contextlib](https://docs.python.org/3/library/contextlib.html)

Next: [Type hints](python_type_hints.md) · Back to [Start here](START_HERE.md)
