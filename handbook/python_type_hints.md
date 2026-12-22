# Type Hints in Python

How to say which types your code expects, so that your editor and a type checker find mistakes before you run it.
**Requires Python 3.11 or later.** Every example runs on its own.

| You are | Read |
|---|---|
| New to type hints | Sections 1 to 3 are enough to start |
| Looking something up | [Which hint?](#2-which-hint-do-i-write) |
| Writing a library, or preparing for an interview | Sections [5](#5-describe-what-an-object-can-do), [6](#6-generic-functions-and-classes) and [10](#10-explain-it-aloud) |

## Contents

1. [What hints do, and what they don't](#1-what-hints-do-and-what-they-dont)
2. [Which hint do I write?](#2-which-hint-do-i-write)
3. ["Or nothing": work with `None`](#3-or-nothing-work-with-none)
4. [Dictionaries and records](#4-dictionaries-and-records)
5. [Describe what an object can do](#5-describe-what-an-object-can-do)
6. [Generic functions and classes](#6-generic-functions-and-classes)
7. [Check your project](#7-check-your-project)
8. [Check before you finish](#8-check-before-you-finish)
9. [Practice](#9-practice)
10. [Explain it aloud](#10-explain-it-aloud)

---

## 1. What hints do, and what they don't

```python
def total(prices: list[float], discount: float = 0) -> float:
    return sum(prices) * (1 - discount)


print(total([4, 6], discount=0.5))
print(total.__annotations__["discount"])


def double(n: int) -> int:
    return n * 2


print(double("ab"))          # the hint says int, but Python doesn't check
```

Output:

```text
5.0
<class 'float'>
abab
```

Python **doesn't check** hints when it runs. Three tools do something with them:

| Tool | Does |
|---|---|
| Your editor | Suggests names, and underlines mistakes |
| A type checker: `mypy`, `pyright` | Checks the whole project, usually in CI |
| Libraries such as pydantic and FastAPI | Read the hints, and check real data |

**Where to start?** Add hints to the parameters and results of your functions. Inside a function, the checker usually works it out by itself.

---

## 2. Which hint do I write?

| The value is | Write |
|---|---|
| Text, a number, yes or no | `str`, `int`, `float`, `bool` |
| Nothing | `None` |
| Text or nothing | `str \| None` |
| One of two types | `int \| str` |
| A list of text | `list[str]` |
| A dictionary from text to numbers | `dict[str, int]` |
| A tuple with exactly these two | `tuple[str, int]` |
| A tuple of any length | `tuple[int, ...]` |
| Anything you can loop over (a parameter) | `Iterable[str]` |
| Anything with a length and positions | `Sequence[str]` |
| A dictionary that you only read | `Mapping[str, int]` |
| A function | `Callable[[int, str], bool]` |
| What a generator function returns | `Iterator[int]` |
| One of a few fixed texts | `Literal["small", "large"]` |
| An object of this same class | `Self` |
| A value that never changes | `Final` |
| Anything, and please don't check | `Any` |

`Iterable`, `Sequence`, `Mapping`, `Callable` and `Iterator` come from `collections.abc`. The last four come from `typing`.

**Older code** uses `Optional[str]`, `Union[int, str]`, `List[str]` and `Dict[str, int]`. They mean the same as `str | None`, `int | str`, `list[str]` and `dict[str, int]`.

**A good rule:** accept a wide type, return an exact one. Take `Iterable[str]`, and give back `list[str]`.

---

## 3. "Or nothing": work with `None`

```python
def find_email(name: str) -> str | None:
    return {"Mia": "mia@example.com"}.get(name)


email = find_email("Raj")
# email.upper()            # a type checker stops you here: email may be None

if email is not None:      # after this test, the checker knows that it is a str
    print(email.upper())
else:
    print("no email")
```

Output:

```text
no email
```

This is the most useful thing about hints: they find the place where you forgot about `None`. The checker follows `if`, `isinstance()`, `match` and `return`. This is called **narrowing**.

---

## 4. Dictionaries and records

```python
from dataclasses import dataclass
from typing import NotRequired, TypedDict


class OrderData(TypedDict):          # still a plain dictionary, such as JSON
    item: str
    price: float
    note: NotRequired[str]


@dataclass(frozen=True)
class Order:                         # a real class, with attributes and methods
    item: str
    price: float


data: OrderData = {"item": "tea", "price": 4.0}
order = Order(item=data["item"], price=data["price"])
print(order, order.price)
```

Output:

```text
Order(item='tea', price=4.0) 4.0
```

| Use | When |
|---|---|
| `dict[str, float]` | Any keys, all values the same type |
| `TypedDict` | Fixed keys, and it must stay a dictionary |
| `@dataclass` | Your own data inside the program |
| pydantic | Data from outside that you must check while running |

Give a long type a name: `type Prices = dict[str, list[float]]` in Python 3.12 or later. In 3.11, write `Prices = dict[str, list[float]]`.

---

## 5. Describe what an object can do

A `Protocol` accepts **any** class with the right methods. The class doesn't need to know about the protocol:

```python
from typing import Protocol


class Notifier(Protocol):
    def send(self, text: str) -> None: ...


class Email:
    def send(self, text: str) -> None:
        print("email:", text)


class FakeNotifier:                       # for tests
    def __init__(self) -> None:
        self.sent: list[str] = []

    def send(self, text: str) -> None:
        self.sent.append(text)


def warn(notifier: Notifier) -> None:
    notifier.send("disk almost full")


warn(Email())
fake = FakeNotifier()
warn(fake)
print(fake.sent)
```

Output:

```text
email: disk almost full
['disk almost full']
```

| | Protocol | Abstract base class (ABC) |
|---|---|---|
| The class must inherit from it | No | Yes |
| Can share code | Rarely used for that | Yes |
| Missing method found by | The type checker | Python, when you create an object |

---

## 6. Generic functions and classes

"It returns the same type that it gets." `T` stands for that type:

```python
from collections.abc import Callable, Iterable
from typing import Generic, TypeVar

T = TypeVar("T")


def first(items: Iterable[T], test: Callable[[T], bool]) -> T | None:
    return next((item for item in items if test(item)), None)


class Stack(Generic[T]):
    def __init__(self) -> None:
        self._items: list[T] = []

    def push(self, item: T) -> None:
        self._items.append(item)

    def pop(self) -> T:
        return self._items.pop()


print(first([4, 15, 8], lambda n: n > 10))
stack: Stack[str] = Stack()
stack.push("a")
print(stack.pop())
```

Output:

```text
15
a
```

Python 3.12 or later has a shorter form. You don't need `TypeVar` or `Generic`:

```python
def first[T](items: Iterable[T], test: Callable[[T], bool]) -> T | None: ...

class Stack[T]: ...
```

### Keep the types when you write a decorator

```python
from collections.abc import Callable
from functools import wraps
from typing import ParamSpec, TypeVar

P = ParamSpec("P")               # all the parameters
R = TypeVar("R")                 # the result


def logged(func: Callable[P, R]) -> Callable[P, R]:
    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        print("calling", func.__name__)
        return func(*args, **kwargs)
    return wrapper


@logged
def add(a: int, b: int) -> int:
    return a + b


print(add(2, 3))
```

Output:

```text
calling add
5
```

---

## 7. Check your project

```bash
python -m pip install mypy
python -m mypy src
```

| You want to | Do |
|---|---|
| Start in an old project | Check one folder first. Untyped functions are skipped by default |
| Be strict in a new one | `strict = true` under `[tool.mypy]` in `pyproject.toml` |
| Ignore one line | `# type: ignore[arg-type]`, with a reason |
| See what the checker thinks | `reveal_type(x)` |
| Say that you know better | `cast(str, x)`. Nothing is checked or converted |

**Watch out:**

- `Any` turns checking off, and it spreads to everything that uses the value. If you really accept anything, write `object`.
- `float` also accepts an `int`. `list[float]` doesn't accept a `list[int]`, because someone could add a float to it. `Sequence[float]` does.
- Hints don't make a program faster, and they don't check data from users. Check that yourself.

---

## 8. Check before you finish

- Do all public functions have hints for the parameters and the result?
- Does every function that can return `None` say so?
- Is there an `Any` that could be a real type?
- Do the hints still fit on one line? If not, give the type a name.

---

## 9. Practice

Add hints:

1. `def count_words(text): return dict(Counter(text.split()))`
2. `def apply(items, action): return [action(item) for item in items]`
3. `def largest(numbers): return max(numbers) if numbers else None`

<details>
<summary>Answers</summary>

```python
from collections import Counter
from collections.abc import Callable, Iterable, Sequence
from typing import TypeVar

T = TypeVar("T")
R = TypeVar("R")


def count_words(text: str) -> dict[str, int]:
    return dict(Counter(text.split()))


def apply(items: Iterable[T], action: Callable[[T], R]) -> list[R]:
    return [action(item) for item in items]


def largest(numbers: Sequence[float]) -> float | None:
    return max(numbers) if numbers else None


print(count_words("a b a"), apply(["a", "bc"], len), largest([]), largest([2, 7]))
```

Output:

```text
{'a': 2, 'b': 1} [1, 2] None 7
```

`largest` needs a `Sequence`, not an `Iterable`: a generator is always true, even when it is empty.

</details>

---

## 10. Explain it aloud

<details>
<summary>Do type hints make Python statically typed?</summary>

No. Python ignores them when it runs. A separate tool checks them, and you can add them little by little ("gradual typing").

</details>

<details>
<summary>What is the difference between <code>Any</code> and <code>object</code>?</summary>

Both accept every value. With `Any`, the checker allows everything you do with it. With `object`, it allows only what works for every object, until you test the type.

</details>

<details>
<summary>What is duck typing, and how does <code>Protocol</code> help?</summary>

If an object has the methods you need, you can use it, whatever its class is. A `Protocol` writes those methods down, so that a type checker can check them without inheritance.

</details>

---

Docs: [typing](https://docs.python.org/3/library/typing.html) · [mypy cheat sheet](https://mypy.readthedocs.io/en/stable/cheat_sheet_py3.html) · [typing guide](https://typing.python.org/)

Next: [Standard library toolbox](python_stdlib_toolbox.md) · Back to [Start here](START_HERE.md)
