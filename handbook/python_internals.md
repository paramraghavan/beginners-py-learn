# How Python Works

What happens under the surface, and which of it changes how you write code.
**Requires Python 3.11 or later.** Every example runs on its own.

| You are | Read |
|---|---|
| New to Python | You can skip this page for now |
| Experienced | Any section. Each one ends with what it means for your code |
| Preparing for an interview | Sections [2](#2-names-point-to-objects), [4](#4-memory), [5](#5-the-gil) and [9](#9-explain-it-aloud) |

## Contents

1. [From your file to a running program](#1-from-your-file-to-a-running-program)
2. [Names point to objects](#2-names-point-to-objects)
3. [How a dictionary finds a key](#3-how-a-dictionary-finds-a-key)
4. [Memory](#4-memory)
5. [The GIL](#5-the-gil)
6. [How Python finds an attribute](#6-how-python-finds-an-attribute)
7. [What happens on import](#7-what-happens-on-import)
8. [Practice](#8-practice)
9. [Explain it aloud](#9-explain-it-aloud)

---

## 1. From your file to a running program

1. Python translates your file to **bytecode**: simple instructions for an imaginary computer. A missing bracket is found here, before any line runs.
2. The **interpreter** runs the bytecode, one instruction at a time. A misspelled name is found here, only when its line runs.

The usual interpreter is called **CPython**. Imported files keep their bytecode in `__pycache__`, so the next start is faster. You can delete that folder safely.

```python
import dis


def add(a, b):
    return a + b


print([step.opname for step in dis.get_instructions(add) if "BINARY" in step.opname])
```

Output:

```text
['BINARY_OP']
```

Since Python 3.11, the interpreter replaces instructions that run often with faster versions. Python 3.13 and later also contain an experimental **JIT** compiler, which turns busy parts into machine code. It is off by default.

**For your code:** short functions with simple types already run faster in new versions. An upgrade is often the cheapest speed-up.

---

## 2. Names point to objects

Everything is an object: numbers, functions, classes, modules. A name is a label on one of them.

```python
a = [1, 2]
b = a                          # one object, two names
c = list(a)                    # a new object with the same items
print(a == b, a is b, a == c, a is c)

text = "tea"
before = text
text += "s"                    # a string can't change: a new object
print(before, text)

items = other = [1]
items += [2]                   # a list can: the same object changed
print(other)

box = ([1], "fixed")           # a tuple can't change, but the list inside can
box[0].append(2)
print(box)
```

Output:

```text
True True True False
tea teas
[1, 2]
([1, 2], 'fixed')
```

| Can't change (**immutable**) | Can change (**mutable**) |
|---|---|
| `int`, `float`, `str`, `bool`, `None`, `tuple`, `frozenset`, `bytes` | `list`, `dict`, `set`, `bytearray`, most of your own classes |

**For your code:** use `is` only for `None`. Copy a list before you change it, if others use it. More: [names and copies](python_collections.md#7-names-and-copies)

---

## 3. How a dictionary finds a key

`hash(key)` gives a number, and the number tells Python where to look. So a search takes about the same time in a small and in a large dictionary.

Two rules follow:

1. A key must be **hashable**. In practice, it can't change.
2. If `a == b`, then `hash(a) == hash(b)` must be true.

```python
prices = {1: "int"}
prices[1.0] = "float"          # 1 == 1.0, so it is the same key
prices[True] = "bool"          # and so is True
print(prices)


class Point:
    def __init__(self, x, y):
        self.x, self.y = x, y

    def __eq__(self, other):
        return isinstance(other, Point) and (self.x, self.y) == (other.x, other.y)

    def __hash__(self):                    # without this, Point can't be a key
        return hash((self.x, self.y))


print(Point(1, 2) in {Point(1, 2)})
```

Output:

```text
{1: 'bool'}
True
```

**For your code:** `@dataclass(frozen=True)` writes both methods for you.

---

## 4. Memory

CPython counts how many references each object has. At zero, it frees the object **at once**. This is **reference counting**.

Two objects that point to each other never reach zero. The **garbage collector** finds these circles from time to time.

```python
import gc
import weakref


class Node:
    pass


node = Node()
watch = weakref.ref(node)            # looks at the object without keeping it alive
del node
print("freed at once:", watch() is None)

a, b = Node(), Node()
a.other, b.other = b, a              # a circle
watch = weakref.ref(a)
gc.disable()                         # only for this demonstration
del a, b
print("still there:", watch() is not None)
gc.collect()
print("freed by the collector:", watch() is None)
gc.enable()
```

Output:

```text
freed at once: True
still there: True
freed by the collector: True
```

**Memory that keeps growing** usually has a normal cause: a global list or cache that nobody empties, or a loop that keeps every result. Find it with [`tracemalloc`](python_performance.md#6-use-less-memory).

**For your code:** don't rely on the moment when an object is freed. Close files and connections with `with`.

---

## 5. The GIL

The **global interpreter lock** lets only **one thread at a time** run Python code in a process.

| Your threads mostly | With the GIL |
|---|---|
| **Wait**: network, disk, database | Threads help. A waiting thread lets the others run |
| **Calculate** in pure Python | Threads don't help. Use processes |
| Calculate inside NumPy and similar | Often helps, because these libraries release the lock |

**Watch out:** the GIL protects **Python**, not **your data**. `count += 1` is several steps, and another thread can run between them. You still need a [lock](python_concurrency.md#5-share-data-between-threads).

### Python without the GIL

There is a second build of Python, called **free-threaded**, in which threads really run at the same time.

| Version | Status |
|---|---|
| 3.13 | Experimental |
| 3.14 and later | Officially supported, but still a separate build. The normal Python has the GIL |

```python
import sys

check = getattr(sys, "_is_gil_enabled", lambda: True)       # exists since 3.13
print("GIL on:", check())
```

Output:

```text
GIL on: True
```

Code with one thread runs a little slower in that build, and some libraries with C code don't support it yet. Test before you change.

---

## 6. How Python finds an attribute

For `order.total`, Python looks in this order:

1. A `property` (or another data descriptor) in the class
2. The object itself: `order.__dict__`
3. The class, then its parents, in the order of the **MRO**
4. `__getattr__`, if the class has one

```python
class Base:
    def hello(self):
        return "Base"


class Left(Base):
    def hello(self):
        return "Left > " + super().hello()


class Right(Base):
    def hello(self):
        return "Right > " + super().hello()


class Both(Left, Right):
    pass


print([c.__name__ for c in Both.__mro__])
print(Both().hello())             # super() means "the next in this list", not "my parent"


class Counter:
    seen = []                     # one list for ALL objects

    def __init__(self):
        self.mine = []            # one for each object


one, two = Counter(), Counter()
one.seen.append(1)
one.mine.append(1)
print(two.seen, two.mine)
```

Output:

```text
['Both', 'Left', 'Right', 'Base', 'object']
Left > Right > Base
[1] []
```

**For your code:** create lists and dictionaries in `__init__`, not in the class. More: [object-oriented programming](python_oop.md)

---

## 7. What happens on import

1. Is it in `sys.modules`? Then use that one. Done.
2. Look through the folders in `sys.path`, in order.
3. Create the module, put it in `sys.modules`, and **then** run the file from top to bottom.

Step 3 explains [circular imports](python_modules_packages.md#two-files-that-import-each-other): the second file finds the first one half-finished.

**For your code:** no slow work and no connections at the top level of a module.

---

## 8. Practice

What does each part print? Decide first.

```python
# 1
row = [0] * 2
grid = [row] * 2
grid[0][0] = 9
print(grid)

# 2
a = (1, [2])
try:
    a[1] += [3]
except TypeError:
    print("error")
print(a)

# 3
def f():
    try:
        return "try"
    finally:
        print("finally")
print(f())

# 4
print([1, 2] is [1, 2], () == [], "a" < "B")
```

<details>
<summary>Answers</summary>

```python
row = [0] * 2
grid = [row] * 2
grid[0][0] = 9
print(grid)                 # both rows are the same list

a = (1, [2])
try:
    a[1] += [3]             # the list changes first, then the tuple refuses the new value
except TypeError:
    print("error")
print(a)


def f():
    try:
        return "try"
    finally:
        print("finally")    # runs before the caller gets the value


print(f())

first, second = [1, 2], [1, 2]
print(first is second, () == [], "a" < "B")     # capital letters come first
```

Output:

```text
[[9, 0], [9, 0]]
error
(1, [2, 3])
finally
try
False False False
```

</details>

---

## 9. Explain it aloud

<details>
<summary>Is Python compiled or interpreted?</summary>

Both. CPython compiles the source to bytecode, and an interpreter runs the bytecode.

</details>

<details>
<summary>What is the GIL, and when does it matter?</summary>

A lock that lets only one thread at a time run Python code. It hardly matters when threads wait for a network or a disk. It matters for calculations, where you use processes, a library such as NumPy, or the free-threaded build.

</details>

<details>
<summary>How does Python free memory?</summary>

It counts references, and frees an object when the count reaches zero. A garbage collector finds objects that only point to each other.

</details>

<details>
<summary>What is the MRO?</summary>

The method resolution order: the list of classes in which Python looks for a method. `super()` goes to the next class in this list. See it with `Class.__mro__`.

</details>

<details>
<summary>What does <code>__slots__</code> do?</summary>

It gives a class a fixed list of attributes and no `__dict__`. That saves memory when you have very many small objects. `@dataclass(slots=True)` writes it for you.

</details>

---

Docs: [data model](https://docs.python.org/3/reference/datamodel.html) · [free-threaded Python](https://docs.python.org/3/howto/free-threading-python.html) · [gc](https://docs.python.org/3/library/gc.html)

Next: [Concurrency](python_concurrency.md) · Back to [Start here](START_HERE.md)
