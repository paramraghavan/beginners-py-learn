# Object-Oriented Programming in Python 3

A practical guide to how classes and objects work in Python, what makes Python's take on OOP different from Java or C++, and the habits that make class-based code easy to read and test.
**Requires Python 3.10 or later.** Every example runs on its own.

New to classes? Start with [Chapter 5 of the study guide](python-study-guide.md#chapter-5-object-oriented-programming), then come back here. For applying these ideas to common problems, see [Python Design Patterns](python_design_patterns.md).

## Contents

1. [Do You Need a Class?](#1-do-you-need-a-class)
2. [Classes, Objects and `self`](#2-classes-objects-and-self)
3. [Instance vs Class Attributes](#3-instance-vs-class-attributes)
4. [Encapsulation the Python Way](#4-encapsulation-the-python-way)
5. [Properties: Validation Without Getters and Setters](#5-properties-validation-without-getters-and-setters)
6. [Class Methods and Static Methods](#6-class-methods-and-static-methods)
7. [Inheritance and `super()`](#7-inheritance-and-super)
8. [Multiple Inheritance, MRO and Mixins](#8-multiple-inheritance-mro-and-mixins)
9. [Polymorphism and Duck Typing](#9-polymorphism-and-duck-typing)
10. [Abstract Base Classes and Protocols](#10-abstract-base-classes-and-protocols)
11. [Composition Over Inheritance](#11-composition-over-inheritance)
12. [Special (Dunder) Methods](#12-special-dunder-methods)
13. [Equality and Hashing](#13-equality-and-hashing)
14. [Dataclasses](#14-dataclasses)
15. [`__slots__`](#15-__slots__)
16. [Enums](#16-enums)
17. [Custom Exception Classes](#17-custom-exception-classes)
18. [SOLID Principles in Python](#18-solid-principles-in-python)
19. [Common Mistakes](#19-common-mistakes)
20. [Interview Questions](#20-interview-questions)
21. [Cheat Sheet](#21-cheat-sheet)

---

## 1. Do You Need a Class?

Python doesn't force everything into classes the way Java does. Functions, modules and plain data structures are often enough.

| Use a **function** when... | Use a **class** when... |
|---|---|
| You transform input into output | Data and the operations on it belong together |
| There's no state to remember between calls | An object has state that changes over time (a bank account, a connection) |
| You'd write a class with just `__init__` and one method | You need several related methods sharing the same data |
| | You want multiple interchangeable implementations of one interface |

A class with only `__init__` and one other method is usually a function in disguise:

```python
# Unnecessary class
class Greeter:
    def __init__(self, name):
        self.name = name

    def greet(self):
        return f"Hello, {self.name}!"


# Same thing, simpler
def greet(name):
    return f"Hello, {name}!"


print(Greeter("Ana").greet())
print(greet("Ana"))
```

Output:

```text
Hello, Ana!
Hello, Ana!
```

---

## 2. Classes, Objects and `self`

A **class** is a blueprint. An **object** (or instance) is one thing built from it. `__init__` runs when an object is created and sets its starting data. `self` is the object the method was called on; Python passes it in automatically.

```python
class BankAccount:
    def __init__(self, owner: str, balance: float = 0.0):
        self.owner = owner          # instance attributes: each object has its own
        self.balance = balance

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("deposit must be positive")
        self.balance += amount

    def withdraw(self, amount: float) -> None:
        if amount > self.balance:
            raise ValueError("insufficient funds")
        self.balance -= amount


ana = BankAccount("Ana", 100)
raj = BankAccount("Raj")

ana.deposit(50)
raj.deposit(20)
print(ana.owner, ana.balance)
print(raj.owner, raj.balance)

# ana.deposit(50) is really shorthand for:
BankAccount.deposit(ana, 50)
print(ana.balance)
```

Output:

```text
Ana 150
Raj 20.0
200
```

The last two lines show what `self` really is: `ana.deposit(50)` is the same as `BankAccount.deposit(ana, 50)`. There's nothing magic about the name `self`; it's just a convention everyone follows.

---

## 3. Instance vs Class Attributes

- **Instance attributes** are set on `self` (usually in `__init__`). Each object has its own copy.
- **Class attributes** are defined in the class body. **All objects share one copy.**

```python
class Employee:
    company = "Acme"            # class attribute: shared
    headcount = 0

    def __init__(self, name: str):
        self.name = name        # instance attribute: per object
        Employee.headcount += 1


a = Employee("Ana")
b = Employee("Raj")
print(a.company, b.company, Employee.headcount)

Employee.company = "Acme Corp"   # change it once, everyone sees it
print(a.company, b.company)
```

Output:

```text
Acme Acme 2
Acme Corp Acme Corp
```

**The classic bug:** a mutable class attribute (a list or dict) is shared by every instance.

```python
class Team:
    members = []                 # BUG: one list shared by every team

    def add(self, name):
        self.members.append(name)


class FixedTeam:
    def __init__(self):
        self.members = []        # each team gets its own list

    def add(self, name):
        self.members.append(name)


red, blue = Team(), Team()
red.add("Ana")
print("Buggy blue team:", blue.members)

red, blue = FixedTeam(), FixedTeam()
red.add("Ana")
print("Fixed blue team:", blue.members)
```

Output:

```text
Buggy blue team: ['Ana']
Fixed blue team: []
```

**Rule:** use class attributes for constants and shared configuration; create anything mutable in `__init__`.

---

## 4. Encapsulation the Python Way

Python has no `private` keyword. It relies on naming conventions:

| Name | Meaning |
|---|---|
| `name` | Public: part of the class's interface |
| `_name` | "Internal, please don't touch." Not enforced, but every Python developer respects it |
| `__name` | Name mangling: Python renames it to `_ClassName__name` to avoid **accidental** clashes in subclasses. It isn't real privacy |

```python
class Account:
    def __init__(self, balance):
        self._balance = balance     # internal by convention
        self.__pin = "1234"         # name-mangled


acct = Account(100)
print(acct._balance)                # works, but you're breaking the convention

try:
    print(acct.__pin)
except AttributeError as error:
    print("AttributeError:", error)

print(acct._Account__pin)           # the mangled name is still reachable
```

Output:

```text
100
AttributeError: 'Account' object has no attribute '__pin'
1234
```

Python's philosophy is "we're all consenting adults here": mark internals with one underscore, and trust callers not to depend on them. Use double underscores only to prevent name clashes in classes designed to be subclassed.

---

## 5. Properties: Validation Without Getters and Setters

In Java you write `getBalance()` and `setBalance()` up front, just in case. In Python, **start with a plain attribute**. If you later need validation or a computed value, switch to `@property`. Callers keep writing `obj.attr` and never notice the change.

```python
class Temperature:
    def __init__(self, celsius: float):
        self.celsius = celsius            # goes through the setter below

    @property
    def celsius(self) -> float:
        return self._celsius

    @celsius.setter
    def celsius(self, value: float) -> None:
        if value < -273.15:
            raise ValueError("below absolute zero")
        self._celsius = value

    @property
    def fahrenheit(self) -> float:        # computed, read-only
        return self._celsius * 9 / 5 + 32


t = Temperature(25)
print(t.celsius, t.fahrenheit)
t.celsius = 100
print(t.celsius, t.fahrenheit)

try:
    t.celsius = -300
except ValueError as error:
    print("ValueError:", error)

try:
    t.fahrenheit = 50
except AttributeError as error:
    print("AttributeError: fahrenheit is read-only")
```

Output:

```text
25 77.0
100 212.0
ValueError: below absolute zero
AttributeError: fahrenheit is read-only
```

**Use properties for:** validation, computed values, and read-only attributes.
**Avoid:** slow work inside a property. Callers expect `obj.x` to be cheap. If it does a database query, make it a method (`obj.load_x()`) so the cost is visible.

---

## 6. Class Methods and Static Methods

| Kind | First argument | Typical use |
|---|---|---|
| Instance method | `self` (the object) | Most methods: work with one object's data |
| `@classmethod` | `cls` (the class) | **Alternative constructors**: create objects from other formats |
| `@staticmethod` | nothing | A helper that belongs with the class but needs neither object nor class |

```python
from datetime import date


class Person:
    def __init__(self, name: str, birth_year: int):
        self.name = name
        self.birth_year = birth_year

    @classmethod
    def from_string(cls, text: str) -> "Person":
        """Alternative constructor: 'Ana,1990' -> Person."""
        name, year = text.split(",")
        return cls(name.strip(), int(year))

    @staticmethod
    def is_valid_year(year: int) -> bool:
        return 1900 <= year <= date.today().year

    def age_in(self, year: int) -> int:
        return year - self.birth_year


p = Person.from_string("Ana, 1990")
print(p.name, p.age_in(2026))
print(Person.is_valid_year(1850))


class Student(Person):
    pass


s = Student.from_string("Raj, 2004")
print(type(s).__name__)     # cls makes the subclass, not Person
```

Output:

```text
Ana 36
False
Student
```

Using `cls(...)` instead of `Person(...)` in the class method means `Student.from_string` builds a `Student`. Subclasses inherit the alternative constructor for free. Standard library examples include `dict.fromkeys()`, `datetime.fromisoformat()` and `int.from_bytes()`.

---

## 7. Inheritance and `super()`

A subclass inherits everything from its parent and can **override** methods. `super()` calls the parent's version, so you extend behavior instead of copying it.

```python
class Shape:
    def __init__(self, name: str):
        self.name = name

    def area(self) -> float:
        raise NotImplementedError

    def describe(self) -> str:
        return f"{self.name} with area {self.area():.2f}"


class Rectangle(Shape):
    def __init__(self, width: float, height: float):
        super().__init__("rectangle")      # let the parent set its part
        self.width = width
        self.height = height

    def area(self) -> float:
        return self.width * self.height


class Square(Rectangle):
    def __init__(self, side: float):
        super().__init__(side, side)
        self.name = "square"


for shape in (Rectangle(3, 4), Square(5)):
    print(shape.describe())

print(isinstance(Square(1), Rectangle), issubclass(Square, Shape))
```

Output:

```text
rectangle with area 12.00
square with area 25.00
True True
```

**Always call `super().__init__(...)`** when a subclass defines its own `__init__`. Otherwise the parent's setup never runs and its attributes are missing.

**Watch out:** inheritance means "is a". A `Square` *is a* `Rectangle` here, but if rectangles had independent `set_width`/`set_height` methods, a square would break that promise (the Liskov Substitution Principle, see [section 18](#18-solid-principles-in-python)). When in doubt, prefer composition (section 11).

---

## 8. Multiple Inheritance, MRO and Mixins

Python allows a class to inherit from several parents. To decide which parent's method wins, Python computes the **Method Resolution Order (MRO)**: a single, predictable lookup order.

```python
class A:
    def hello(self):
        return "A"


class B(A):
    def hello(self):
        return "B -> " + super().hello()


class C(A):
    def hello(self):
        return "C -> " + super().hello()


class D(B, C):
    def hello(self):
        return "D -> " + super().hello()


print(D().hello())
print([cls.__name__ for cls in D.__mro__])
```

Output:

```text
D -> B -> C -> A
['D', 'B', 'C', 'A', 'object']
```

Notice that `super()` in `B` called `C`, not `A`. **`super()` means "the next class in the MRO"**, not "my parent". That's what lets every class in a diamond run exactly once.

**Mixins** are the practical use of multiple inheritance: small classes that add one capability and aren't meant to be used alone.

```python
import json


class JsonMixin:
    def to_json(self) -> str:
        return json.dumps(self.__dict__)


class ReprMixin:
    def __repr__(self) -> str:
        fields = ", ".join(f"{k}={v!r}" for k, v in self.__dict__.items())
        return f"{type(self).__name__}({fields})"


class User(JsonMixin, ReprMixin):
    def __init__(self, name: str, email: str):
        self.name = name
        self.email = email


u = User("Ana", "ana@example.com")
print(u)
print(u.to_json())
```

Output:

```text
User(name='Ana', email='ana@example.com')
{"name": "Ana", "email": "ana@example.com"}
```

**Guidelines:** keep mixins small and stateless (no `__init__`), name them `...Mixin`, and list them before the main base class. Avoid deep diamond hierarchies in your own code.

---

## 9. Polymorphism and Duck Typing

**Polymorphism** means different objects respond to the same method call in their own way. In Python, they **don't need a shared parent class**. If it walks like a duck and quacks like a duck, Python treats it as a duck.

```python
class Dog:
    def speak(self):
        return "Woof"


class Robot:
    def speak(self):
        return "Beep boop"


class Recording:
    def __init__(self, text):
        self.text = text

    def speak(self):
        return self.text


for thing in (Dog(), Robot(), Recording("Hello!")):
    print(type(thing).__name__, "says", thing.speak())
```

Output:

```text
Dog says Woof
Robot says Beep boop
Recording says Hello!
```

`Dog`, `Robot` and `Recording` share nothing except a `speak` method, and that's enough. The same idea is why `len()` works on lists, strings and your own classes (anything with `__len__`), and why any object with `read()` can stand in for a file.

**Style tip, EAFP:** "Easier to Ask Forgiveness than Permission". Instead of checking `hasattr(obj, "speak")` first, just call it and handle `AttributeError` if that's a real possibility.

---

## 10. Abstract Base Classes and Protocols

Duck typing is flexible, but sometimes you want a guarantee. Python offers two tools:

| | `abc.ABC` (nominal) | `typing.Protocol` (structural) |
|---|---|---|
| How a class qualifies | Must **inherit** from it | Just has the right methods |
| Checked when | Creating an instance (runtime) | By type checkers like mypy (static) |
| Can share code | Yes, concrete helper methods | Rarely used for that |
| Best for | Your own class hierarchies, frameworks | Accepting third-party or unrelated classes |

```python
from abc import ABC, abstractmethod
from typing import Protocol


# --- ABC: subclasses must implement the abstract methods ---
class Storage(ABC):
    @abstractmethod
    def save(self, key: str, data: bytes) -> None: ...

    def save_text(self, key: str, text: str) -> None:   # shared concrete method
        self.save(key, text.encode())


class MemoryStorage(Storage):
    def __init__(self):
        self.items = {}

    def save(self, key, data):
        self.items[key] = data


class Incomplete(Storage):
    pass


store = MemoryStorage()
store.save_text("greeting", "hi")
print(store.items)

try:
    Incomplete()
except TypeError:
    print("TypeError: Incomplete must implement save()")


# --- Protocol: anything with the right method qualifies, no inheritance ---
class SupportsClose(Protocol):
    def close(self) -> None: ...


class Database:                  # does NOT inherit from SupportsClose
    def close(self) -> None:
        print("database closed")


def shutdown(resources: list[SupportsClose]) -> None:
    for resource in resources:
        resource.close()


shutdown([Database()])
```

Output:

```text
{'greeting': b'hi'}
TypeError: Incomplete must implement save()
database closed
```

**Use an ABC** when you own the hierarchy and want to share code or fail fast on a missing method. **Use a Protocol** when you want to accept any object with the right shape, including classes you can't modify.

---

## 11. Composition Over Inheritance

**Inheritance** says a class *is a* kind of another. **Composition** says a class *has a* helper object and delegates work to it. Composition is usually more flexible: you can swap parts at runtime and test them separately, and you avoid fragile deep hierarchies.

```python
# Inheritance approach: one subclass per combination quickly explodes
# (EmailCsvReport, EmailPdfReport, SlackCsvReport, SlackPdfReport, ...)

# Composition approach: a report HAS a formatter and a sender
class CsvFormatter:
    def format(self, rows):
        return "\n".join(",".join(map(str, r)) for r in rows)


class TableFormatter:
    def format(self, rows):
        return "\n".join(" | ".join(f"{v:>5}" for v in r) for r in rows)


class ConsoleSender:
    def send(self, text):
        print(text)


class Report:
    def __init__(self, formatter, sender):
        self.formatter = formatter     # parts are injected, easy to swap
        self.sender = sender

    def publish(self, rows):
        self.sender.send(self.formatter.format(rows))


rows = [("id", "qty"), (1, 30), (2, 7)]
Report(CsvFormatter(), ConsoleSender()).publish(rows)
print("---")
Report(TableFormatter(), ConsoleSender()).publish(rows)
```

Output:

```text
id,qty
1,30
2,7
---
   id |   qty
    1 |    30
    2 |     7
```

Two formatters and two senders make four combinations with four small classes, not four subclasses. Add a third formatter and you get two more combinations for one new class.

**Rule of thumb:** inherit when there's a true "is a" relationship and you want to reuse most of the parent's behavior. Otherwise, compose.

---

## 12. Special (Dunder) Methods

"Dunder" (double underscore) methods let your objects work with Python's built-in syntax: `print`, `len`, `for`, `in`, `+`, `==`, `[]`. Implementing them is what makes a class feel native.

```python
class Playlist:
    def __init__(self, name: str, songs: list[str] | None = None):
        self.name = name
        self.songs = list(songs or [])

    def __repr__(self) -> str:                 # for developers: debugging, the REPL
        return f"Playlist({self.name!r}, {self.songs!r})"

    def __str__(self) -> str:                  # for users: print(), str()
        return f"{self.name} ({len(self)} songs)"

    def __len__(self) -> int:                  # len(p)
        return len(self.songs)

    def __iter__(self):                        # for song in p
        return iter(self.songs)

    def __contains__(self, song: str) -> bool: # "x" in p
        return song in self.songs

    def __getitem__(self, index):              # p[0], p[1:3]
        return self.songs[index]

    def __add__(self, other: "Playlist") -> "Playlist":   # p1 + p2
        return Playlist(f"{self.name} + {other.name}", self.songs + other.songs)

    def __bool__(self) -> bool:                # if p:
        return bool(self.songs)


rock = Playlist("Rock", ["Song A", "Song B"])
jazz = Playlist("Jazz", ["Song C"])

print(rock)
print(repr(rock))
print(len(rock), "Song B" in rock, rock[0])
for song in rock + jazz:
    print(" -", song)
print("Empty playlist is truthy?", bool(Playlist("Empty")))
```

Output:

```text
Rock (2 songs)
Playlist('Rock', ['Song A', 'Song B'])
2 True Song A
 - Song A
 - Song B
 - Song C
Empty playlist is truthy? False
```

**Most useful dunders:**

| Method | Enables |
|---|---|
| `__repr__` | Debug output. **Always define it.** Aim for something that looks like the code to recreate the object |
| `__str__` | Friendly `print()` output (falls back to `__repr__` if missing) |
| `__eq__`, `__hash__` | `==`, use as dict keys and in sets (see the next section) |
| `__lt__` + `@functools.total_ordering` | `<`, `>`, `sorted()` |
| `__len__`, `__iter__`, `__contains__`, `__getitem__` | Behave like a collection |
| `__enter__`, `__exit__` | `with` statements (context managers) |
| `__call__` | Call the object like a function: `obj()` |
| `__add__`, `__sub__`, `__mul__`, ... | Arithmetic operators |

---

## 13. Equality and Hashing

By default, `==` on your objects checks **identity** (is it the very same object?), not whether the data matches. Define `__eq__` to compare values.

**The rule:** objects that are equal **must** have the same hash. When you define `__eq__`, Python sets `__hash__` to `None`, which makes the object unhashable, until you define `__hash__` yourself. Only make objects hashable if their compared fields **never change**.

```python
from functools import total_ordering


class PlainPoint:
    def __init__(self, x, y):
        self.x, self.y = x, y


@total_ordering
class Point:
    def __init__(self, x: int, y: int):
        self._x, self._y = x, y

    @property
    def x(self):
        return self._x

    @property
    def y(self):
        return self._y

    def __repr__(self):
        return f"Point({self.x}, {self.y})"

    def __eq__(self, other):
        if not isinstance(other, Point):
            return NotImplemented          # let Python try the other side
        return (self.x, self.y) == (other.x, other.y)

    def __hash__(self):
        return hash((self.x, self.y))      # same fields as __eq__

    def __lt__(self, other):
        if not isinstance(other, Point):
            return NotImplemented
        return (self.x, self.y) < (other.x, other.y)


print("Plain ==:", PlainPoint(1, 2) == PlainPoint(1, 2))
print("Point ==:", Point(1, 2) == Point(1, 2))
print("Set dedupes:", {Point(1, 2), Point(1, 2), Point(3, 4)} == {Point(1, 2), Point(3, 4)})
print("Sorted:", sorted([Point(3, 1), Point(1, 5), Point(1, 2)]))
print("<= from total_ordering:", Point(1, 2) <= Point(1, 2))
```

Output:

```text
Plain ==: False
Point ==: True
Set dedupes: True
Sorted: [Point(1, 2), Point(1, 5), Point(3, 1)]
<= from total_ordering: True
```

`is` vs `==`: `is` checks whether two names point to the **same object**; `==` checks whether they're **equal** by `__eq__`. Use `is` only for singletons like `None` (`if x is None`).

Writing all of this by hand is tedious and error-prone. That's exactly what dataclasses fix.

---

## 14. Dataclasses

`@dataclass` writes `__init__`, `__repr__` and `__eq__` for you from type-annotated fields. Options add ordering, immutability and more. For classes that mainly hold data, it's the default choice.

```python
from dataclasses import dataclass, field, asdict


@dataclass(order=True, frozen=True)
class Version:
    major: int
    minor: int = 0
    patch: int = 0

    def __str__(self):
        return f"{self.major}.{self.minor}.{self.patch}"


@dataclass
class Order:
    order_id: int
    items: list[str] = field(default_factory=list)   # safe mutable default
    total: float = 0.0
    discount: float = 0.0

    def __post_init__(self):                          # validation after __init__
        if not 0 <= self.discount <= 1:
            raise ValueError("discount must be between 0 and 1")

    @property
    def amount_due(self) -> float:
        return round(self.total * (1 - self.discount), 2)


v = Version(1, 4, 2)
print(v, repr(v))
print(sorted([Version(2), Version(1, 10), Version(1, 2, 3)]))
print("Hashable (frozen):", {Version(1), Version(1)} == {Version(1)})

try:
    v.major = 2
except AttributeError:
    print("frozen: can't change fields")

o = Order(1, ["book"], total=40, discount=0.25)
print(o)
print(o.amount_due, asdict(o))

try:
    Order(2, discount=1.5)
except ValueError as error:
    print("ValueError:", error)
```

Output:

```text
1.4.2 Version(major=1, minor=4, patch=2)
[Version(major=1, minor=2, patch=3), Version(major=1, minor=10, patch=0), Version(major=2, minor=0, patch=0)]
Hashable (frozen): True
frozen: can't change fields
Order(order_id=1, items=['book'], total=40, discount=0.25)
30.0 {'order_id': 1, 'items': ['book'], 'total': 40, 'discount': 0.25}
ValueError: discount must be between 0 and 1
```

**Useful options:** `frozen=True` (immutable and hashable), `order=True` (comparison operators), `slots=True` (less memory, faster attribute access), `kw_only=True` (fields must be passed by keyword).
**Related:** `typing.NamedTuple` for small immutable records that should also behave like tuples; Pydantic when you need to validate untrusted input such as API requests or config files.

---

## 15. `__slots__`

Normally each object stores its attributes in a dictionary (`__dict__`), which is flexible but uses memory. `__slots__` declares a fixed set of attributes. Objects then use less memory, and typos that would create new attributes raise an error instead.

```python
import sys


class Regular:
    def __init__(self, x, y):
        self.x, self.y = x, y


class Slotted:
    __slots__ = ("x", "y")

    def __init__(self, x, y):
        self.x, self.y = x, y


r, s = Regular(1, 2), Slotted(1, 2)
print("Regular has __dict__:", hasattr(r, "__dict__"))
print("Slotted has __dict__:", hasattr(s, "__dict__"))

r.z = 3                      # allowed: silently adds an attribute
try:
    s.z = 3                  # not allowed
except AttributeError:
    print("Slotted: can't add attribute 'z'")

print("Regular uses more memory:", sys.getsizeof(r) + sys.getsizeof(r.__dict__) > sys.getsizeof(s))
```

Output:

```text
Regular has __dict__: True
Slotted has __dict__: False
Slotted: can't add attribute 'z'
Regular uses more memory: True
```

**Use it when:** you create millions of small objects (records, nodes, points), or you want typo protection. With dataclasses, just write `@dataclass(slots=True)`.
**Skip it when:** you have only a handful of objects; the saving isn't worth the reduced flexibility.

---

## 16. Enums

An `Enum` is a fixed set of named constants. It replaces "magic strings" like `"pending"`, where a typo silently creates a bug.

```python
from enum import Enum, auto


class Status(Enum):
    PENDING = auto()
    RUNNING = auto()
    DONE = auto()
    FAILED = auto()

    @property
    def is_finished(self) -> bool:
        return self in (Status.DONE, Status.FAILED)


job_status = Status.RUNNING
print(job_status, job_status.name, job_status.is_finished)
print([s.name for s in Status])
print(Status["FAILED"].is_finished)

try:
    Status["DOEN"]                   # typo caught immediately
except KeyError:
    print("KeyError: no status named 'DOEN'")
```

Output:

```text
Status.RUNNING RUNNING False
['PENDING', 'RUNNING', 'DONE', 'FAILED']
True
KeyError: no status named 'DOEN'
```

**Variants:** `StrEnum` (Python 3.11+, members are also strings, handy for JSON and databases), `IntEnum`, and `Flag` for combinable options (`READ | WRITE`).

---

## 17. Custom Exception Classes

Exceptions are classes too. A small hierarchy for your application lets callers catch exactly the errors they can handle, and lets you attach useful data to an error.

```python
class PipelineError(Exception):
    """Base class for all errors in this application."""


class ConfigError(PipelineError):
    pass


class DataQualityError(PipelineError):
    def __init__(self, rule: str, failed_rows: int):
        super().__init__(f"rule '{rule}' failed on {failed_rows} rows")
        self.rule = rule
        self.failed_rows = failed_rows


def run(rows_failing: int):
    if rows_failing:
        raise DataQualityError("amount_positive", rows_failing)
    return "ok"


try:
    run(rows_failing=12)
except DataQualityError as error:          # specific: we can act on the details
    print("DQ failure:", error, "| rule:", error.rule, "| rows:", error.failed_rows)
except PipelineError as error:              # anything else from our app
    print("Pipeline failure:", error)
```

Output:

```text
DQ failure: rule 'amount_positive' failed on 12 rows | rule: amount_positive | rows: 12
```

**Guidelines:** inherit from `Exception`, not `BaseException`. Create one base exception per package, and end names with `Error`. Separate errors that are worth retrying (network timeouts) from ones that aren't (bad data, bad config), so callers can decide what to do.

---

## 18. SOLID Principles in Python

SOLID is five guidelines for maintainable object-oriented code. Here's what each looks like in Python terms:

| Principle | Meaning | Python in practice |
|---|---|---|
| **S**ingle Responsibility | A class should have one reason to change | Separate `Reader`, `Validator`, `Writer` instead of one `DataManager` that does everything |
| **O**pen/Closed | Add behavior by adding code, not editing working code | A registry or dict of handler classes; a new format means a new class, not a new `elif` |
| **L**iskov Substitution | A subclass must work anywhere its parent does | Don't override a method to raise `NotImplementedError`, or narrow what inputs it accepts |
| **I**nterface Segregation | Prefer small, focused interfaces | Small Protocols (`SupportsRead`, `SupportsClose`) instead of one huge base class |
| **D**ependency Inversion | Depend on abstractions; pass dependencies in | `def __init__(self, storage: Storage)`, not `self.storage = S3Storage()` inside the class |

Dependency inversion is the one with the biggest everyday payoff, because it makes classes testable:

```python
class Notifier:
    def __init__(self, sender):              # depends on "something with .send()"
        self.sender = sender

    def alert(self, msg: str) -> None:
        self.sender.send(f"ALERT: {msg}")


class FakeSender:                            # used in tests: no network
    def __init__(self):
        self.sent = []

    def send(self, text):
        self.sent.append(text)


fake = FakeSender()
Notifier(fake).alert("disk full")
assert fake.sent == ["ALERT: disk full"]
print("Notifier tested without sending anything:", fake.sent)
```

Output:

```text
Notifier tested without sending anything: ['ALERT: disk full']
```

---

## 19. Common Mistakes

| Mistake | Why it hurts | Fix |
|---|---|---|
| Mutable default argument: `def __init__(self, items=[])` | One list shared by every object | `items=None`, then `if items is None: items = []`, or `field(default_factory=list)` |
| Mutable class attribute (`members = []` in the class body) | Shared by all instances | Create it in `__init__` |
| Forgetting `super().__init__()` | Parent's attributes are never set | Call it first in the subclass `__init__` |
| Getters and setters for everything | Noise, not Pythonic | Plain attributes; `@property` when needed |
| Defining `__eq__` without `__hash__` | Objects become unhashable (can't go in sets or be dict keys) | Add `__hash__` over the same fields, or use `@dataclass(frozen=True)` |
| Returning `False` instead of `NotImplemented` in `__eq__` | Breaks comparison with other types | `return NotImplemented` for unknown types |
| Deep inheritance trees | Changes ripple unpredictably | Composition and small mixins |
| A "god class" that does everything | Hard to test or change | Split by responsibility |
| No `__repr__` | Debugging shows `<Obj object at 0x...>` | Define `__repr__`, or use a dataclass |
| Using classes where functions would do | Extra code, no benefit | Start with functions; add a class when state and behavior belong together |

---

## 20. Interview Questions

**1. What's the difference between `@classmethod` and `@staticmethod`?**
A class method receives the class (`cls`) and is mainly used for alternative constructors, which subclasses inherit correctly. A static method receives nothing; it's a plain function kept in the class for organization.

**2. What is the MRO, and what does `super()` really do?**
The Method Resolution Order is the order Python searches classes for an attribute (C3 linearization, visible via `Class.__mro__`). `super()` calls the **next class in the MRO**, which isn't always the direct parent in multiple inheritance.

**3. `__new__` vs `__init__`?**
`__new__` creates and returns the object (rarely overridden; used for immutable types and some caching tricks). `__init__` initializes an object that already exists.

**4. `__str__` vs `__repr__`?**
`__repr__` is an unambiguous representation for developers, ideally one that could recreate the object. `__str__` is friendly output for users. `print()` uses `__str__` and falls back to `__repr__`.

**5. Does Python have private attributes?**
No. `_name` is a convention for "internal". `__name` triggers name mangling to `_Class__name`, which prevents accidental clashes in subclasses but isn't real privacy.

**6. Why must equal objects have equal hashes?**
Sets and dicts find items by hash first, then check with `==`. If two equal objects had different hashes, a set could hold "duplicates" and dict lookups would fail.

**7. ABC vs Protocol?**
An ABC requires inheritance and is checked when you create an instance. A Protocol is structural: any class with matching methods qualifies, checked by static type checkers. Protocols suit duck typing and third-party classes.

**8. When would you choose composition over inheritance?**
When the relationship is "has a" rather than "is a", when you need to swap behavior at runtime or in tests, or when inheritance would create a subclass for every combination of features.

**9. What does `@dataclass(frozen=True)` give you?**
Generated `__init__`, `__repr__` and `__eq__`, plus immutability (assigning a field raises an error) and a generated `__hash__`, so instances can be dict keys and set members.

**10. What is duck typing?**
Using an object based on what methods it has, not what class it is. If it has `read()`, it can be treated as a file-like object.

---

## 21. Cheat Sheet

```python
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum, auto
from functools import cached_property
from typing import Protocol


class Base(ABC):                         # abstract base class
    @abstractmethod
    def run(self) -> None: ...


class Mixin:                             # small add-on capability
    def describe(self) -> str:
        return type(self).__name__


class Thing(Mixin, Base):
    count = 0                            # class attribute (shared)

    def __init__(self, name: str):
        super().__init__()
        self.name = name                 # public
        self._cache = {}                 # internal by convention
        Thing.count += 1

    def run(self) -> None:               # implements the abstract method
        print(f"{self.name} running")

    @property
    def upper_name(self) -> str:         # computed attribute
        return self.name.upper()

    @cached_property
    def expensive(self) -> int:          # computed once, then stored
        return len(self.name) * 1000

    @classmethod
    def from_dict(cls, d: dict) -> "Thing":   # alternative constructor
        return cls(d["name"])

    @staticmethod
    def helper(x: int) -> int:           # utility, no self or cls
        return x * 2

    def __repr__(self) -> str:
        return f"Thing({self.name!r})"


class Runner(Protocol):                  # structural interface
    def run(self) -> None: ...


@dataclass(frozen=True, slots=True)
class Point:                             # data container
    x: int
    y: int = 0


class Color(Enum):
    RED = auto()
    GREEN = auto()


t = Thing.from_dict({"name": "demo"})
t.run()
print(t, t.upper_name, t.expensive, Thing.helper(21), t.describe(), Thing.count)
print(Point(1), Color.RED.name)
```

Output:

```text
demo running
Thing('demo') DEMO 4000 42 Thing 1
Point(x=1, y=0) RED
```
