# Functions in Python

How to write functions that are easy to call, test and explain.
**Requires Python 3.11 or later.** Every example runs on its own.

| You are | Read |
|---|---|
| New to Python | [Python 101, topic 6](https://paramraghavan.github.io/sparksql-awsglue/python-101.html#py-functions) first, then sections 2 to 4 here |
| Looking something up | [Jump to a task](#1-jump-to-a-task) |
| Preparing for an interview | Sections [3](#3-default-values-and-the-shared-list), [5](#5-where-python-looks-for-a-name), [6](#6-closures) and [10](#10-explain-it-aloud) |

## Contents

1. [Jump to a task](#1-jump-to-a-task)
2. [Write and call a function](#2-write-and-call-a-function)
3. [Default values and the shared list](#3-default-values-and-the-shared-list)
4. [Control how arguments are passed](#4-control-how-arguments-are-passed)
5. [Where Python looks for a name](#5-where-python-looks-for-a-name)
6. [Closures](#6-closures)
7. [Functions as values](#7-functions-as-values)
8. [Check before you finish](#8-check-before-you-finish)
9. [Practice](#9-practice)
10. [Explain it aloud](#10-explain-it-aloud)

---

## 1. Jump to a task

| I want to | Write |
|---|---|
| Return several values | `return low, high` |
| Make an argument optional | `def f(x, size=10):` |
| Force callers to name an argument | `def f(x, *, size):` |
| Forbid naming an argument | `def f(x, /):` |
| Accept any number of values | `def f(*values):` |
| Accept any named options | `def f(**options):` |
| Pass a list as separate arguments | `f(*items)` |
| Pass a dictionary as named arguments | `f(**settings)` |
| Fill in some arguments now | `functools.partial(f, size=10)` |
| Sort by something | `sorted(items, key=lambda item: item["price"])` |

---

## 2. Write and call a function

```python
def price_with_tax(price, rate=0.20):
    """Return the price including tax."""
    return round(price * (1 + rate), 2)


print(price_with_tax(50))               # by position
print(price_with_tax(50, rate=0.05))    # by name: easier to read


def low_and_high(numbers):
    return min(numbers), max(numbers)   # one tuple with two values


low, high = low_and_high([4, 9, 2])
print(low, high)


def shout(text):
    print(text.upper())                 # prints, but returns nothing


result = shout("hi")
print(result)
```

Output:

```text
60.0
52.5
2 9
HI
None
```

**Return** the result and let the caller print it. Then you can test the function, and use it again.

---

## 3. Default values and the shared list

Python creates a default value **once**, when it reads the `def` line. Every call shares it:

```python
def add_wrong(item, basket=[]):
    basket.append(item)
    return basket


def add_right(item, basket=None):
    if basket is None:
        basket = []                 # a new list for each call
    basket.append(item)
    return basket


print(add_wrong("tea"), add_wrong("cake"))
print(add_right("tea"), add_right("cake"))
```

Output:

```text
['tea', 'cake'] ['tea', 'cake']
['tea'] ['cake']
```

The same trap exists for `{}`, `set()` and `datetime.now()`. Is `None` a real value for your function? Then use a private marker:

```python
MISSING = object()


def find(items, name, default=MISSING):
    if name in items:
        return items[name]
    if default is MISSING:
        raise KeyError(name)
    return default


print(find({"a": 1}, "b", default=None))
```

Output:

```text
None
```

---

## 4. Control how arguments are passed

```python
def resize(image, /, width, *, keep_ratio=True):
    return f"{image} {width} {keep_ratio}"


print(resize("cat.jpg", 200))
print(resize("cat.jpg", width=200, keep_ratio=False))

try:
    resize("cat.jpg", 200, False)           # what would False mean here?
except TypeError as error:
    print(error)
```

Output:

```text
cat.jpg 200 True
cat.jpg 200 False
resize() takes 2 positional arguments but 3 were given
```

| Before `/` | Between | After `*` |
|---|---|---|
| By position only | Either way | By name only |

Put `*` before `True`/`False` options. A call such as `save(data, True, False)` tells the reader nothing.

```python
def report(title, *numbers, **options):
    print(title, numbers, options)


report("Sales", 3, 4, currency="EUR")

values = [1, 2]
settings = {"currency": "USD"}
report("Costs", *values, **settings)        # the same stars, in a call: unpack
```

Output:

```text
Sales (3, 4) {'currency': 'EUR'}
Costs (1, 2) {'currency': 'USD'}
```

### Does the function change my data?

The parameter is a second name for the **same object**. So the question is: does the function change the object, or only give the name a new value?

```python
def change(items):
    items.append(99)          # changes the object: the caller sees it


def replace(items):
    items = [0]               # a new value for the local name: the caller doesn't


numbers = [1, 2]
change(numbers)
replace(numbers)
print(numbers)
```

Output:

```text
[1, 2, 99]
```

---

## 5. Where Python looks for a name

**LEGB**: **L**ocal, **E**nclosing function, **G**lobal (this file), **B**uilt-in. The first match wins.

If a function assigns to a name **anywhere**, that name is local in the whole function:

```python
count = 0


def add_one():
    try:
        count = count + 1       # local here, and it has no value yet
    except UnboundLocalError as error:
        print("UnboundLocalError:", "count" in str(error))


def add_one_better(count):
    return count + 1            # value in, result out


add_one()
count = add_one_better(count)
print(count)
```

Output:

```text
UnboundLocalError: True
1
```

`global count` works too, but then every function can change it, and bugs are hard to find. For a function inside a function, the word is `nonlocal`.

---

## 6. Closures

A function made inside another function remembers its variables. This is a **closure**. [Decorators](python_decorators_context_managers.md) use it.

```python
def make_counter():
    count = 0

    def add_one():
        nonlocal count
        count += 1
        return count

    return add_one


clicks = make_counter()
clicks()
print(clicks(), make_counter()())           # each counter has its own count

wrong = [lambda: n for n in range(3)]
right = [lambda n=n: n for n in range(3)]
print([f() for f in wrong], [f() for f in right])
```

Output:

```text
2 1
[2, 2, 2] [0, 1, 2]
```

**Watch out:** a closure keeps the **variable**, not its value at that moment. In a loop, all the functions see the last value. `n=n` stores the value of this round.

---

## 7. Functions as values

```python
from functools import partial
from operator import itemgetter

people = [{"name": "Raj", "age": 41}, {"name": "Mia", "age": 16}]
print([p["name"] for p in sorted(people, key=lambda p: p["age"])])
print([p["name"] for p in sorted(people, key=itemgetter("name"))])

actions = {"double": lambda n: n * 2, "square": lambda n: n * n}
print(actions["square"](5))                 # a table instead of a long if / elif

to_binary = partial(int, base=2)
print(to_binary("1010"))
```

Output:

```text
['Mia', 'Raj']
['Mia', 'Raj']
25
10
```

Pass the function **without brackets**: `key=len`, not `key=len()`. If a `lambda` needs a name, a comment or a second step, use `def`.

### Recursion

A function can call itself. It suits data that contains itself, such as folders in folders.

```python
def flatten(items):
    result = []
    for item in items:
        if isinstance(item, list):
            result.extend(flatten(item))    # a smaller problem of the same kind
        else:                               # the case that stops
            result.append(item)
    return result


print(flatten([1, [2, [3, 4]], 5]))
```

Output:

```text
[1, 2, 3, 4, 5]
```

Python stops after about 1,000 nested calls. For simple repetition, use a loop.

---

## 8. Check before you finish

- Does the name say what the function does? `load_orders`, not `process`.
- Does it do one thing? "And" in the name is a warning.
- Does every path return a value, or does one path return `None` by accident?
- Does a default value start with `[`, `{` or `set(`? Use `None`.
- Does it change its arguments? Say so in the name or the docstring.
- Can you test it without a file, the internet or today's date? If not, pass those in.

---

## 9. Practice

1. Write `clamp(value, low, high)`: it keeps the value between two limits.
2. Write `average(*numbers)` that raises a clear `ValueError` when there are no numbers.
3. Write `compose(f, g)`: it returns a function that calls `g` first, and then `f`.
4. What does this print, and why?
   `def f(x, seen={}): seen[x] = True; return len(seen)`, then `print(f("a"), f("b"), f("a"))`

<details>
<summary>Answers</summary>

```python
def clamp(value, low, high):
    return max(low, min(value, high))


def average(*numbers):
    if not numbers:
        raise ValueError("average needs at least one number")
    return sum(numbers) / len(numbers)


def compose(f, g):
    return lambda x: f(g(x))


def f(x, seen={}):
    seen[x] = True
    return len(seen)


print(clamp(120, 0, 100), clamp(-5, 0, 100), clamp(50, 0, 100))
print(average(2, 4))
print(compose(str.upper, str.strip)("  hi "))
print(f("a"), f("b"), f("a"))
```

Output:

```text
100 0 50
3.0
HI
1 2 2
```

All calls share one dictionary, so it still holds the earlier keys.

</details>

**Small project:** write a spending tracker with three functions: add a purchase, total by category, and print a report. Compare yours with the [Python 101 solution](https://paramraghavan.github.io/sparksql-awsglue/python-101.html#py-functions).

---

## 10. Explain it aloud

<details>
<summary>Does Python pass by value or by reference?</summary>

Neither. The parameter becomes another name for the same object ("pass by assignment"). If the function changes the object, the caller sees it. If it gives the name a new value, the caller doesn't.

</details>

<details>
<summary>What do <code>*args</code> and <code>**kwargs</code> do?</summary>

In a `def`, they collect extra positional arguments in a tuple and extra named arguments in a dictionary. In a call, `*` and `**` unpack a list and a dictionary. Only the stars matter, not the names.

</details>

<details>
<summary>Why is a list a bad default value?</summary>

It is created once, when Python reads `def`, and all calls share it. Use `None`, and create the list inside.

</details>

<details>
<summary>What is a closure?</summary>

A function that remembers variables from the function around it, even after that function has ended. It keeps the variable, not a copy of its value.

</details>

---

Docs: [defining functions](https://docs.python.org/3/tutorial/controlflow.html#defining-functions) · [functools](https://docs.python.org/3/library/functools.html) · [scopes](https://docs.python.org/3/reference/executionmodel.html#naming-and-binding)

Next: [Errors and debugging](python_errors_debugging.md) · Back to [Start here](START_HERE.md)
