# Python Interview Questions: Explain It Aloud

Forty-four questions, from beginner to senior. Answer each one **aloud** in about 30 seconds, then open it.
**The code runs on Python 3.11 or later.**

## Contents

1. [How to answer](#1-how-to-answer)
2. [Basics](#2-basics)
3. [Functions and classes](#3-functions-and-classes)
4. [How Python works](#4-how-python-works)
5. [Real work](#5-real-work)
6. [Senior questions](#6-senior-questions)
7. [What does it print?](#7-what-does-it-print)
8. [Small tasks to write by hand](#8-small-tasks-to-write-by-hand)

---

## 1. How to answer

1. **One sentence** that answers the question.
2. **Why**, or how it works.
3. **An example** from your own work: "I used this when …"
4. **A limit**: when you would not use it.

You don't know? Say what you do know, and how you would find out. That is better than guessing.

| Level | Expect |
|---|---|
| First job | Sections 2 and 3, and [easy problems](python_algorithms_interview.md#13-practice-plan) |
| Experienced | Everything, with "when would you not use it?" |
| Senior | Section 6, and design questions about systems that you built |

---

## 2. Basics

<details>
<summary>List, tuple, set or dictionary?</summary>

A list for items in order. A tuple for a small group that stays the same. A set for unique items and fast "is it in there?". A dictionary to look things up by a key. [More](python_collections.md#1-which-one-should-i-use)

</details>

<details>
<summary>What is the difference between <code>==</code> and <code>is</code>?</summary>

`==` compares values, and `is` asks whether it is the same object. Use `is` only for `None`. [More](python_basics.md#4-names-and-objects)

</details>

<details>
<summary>What does mutable mean, and why does it matter?</summary>

A mutable object can change: a list, a dictionary, a set. If two names share it, both see the change. Only values that can't change can be dictionary keys. [More](python_internals.md#2-names-point-to-objects)

</details>

<details>
<summary>Shallow copy or deep copy?</summary>

A shallow copy makes a new outer list, but shares what is inside. A deep copy copies everything. The difference shows only when the inner items can change. [More](python_collections.md#7-names-and-copies)

</details>

<details>
<summary>Does Python pass by value or by reference?</summary>

Neither. The parameter becomes another name for the same object. Changing the object is visible to the caller. Giving the name a new value isn't. [More](python_functions.md#4-control-how-arguments-are-passed)

</details>

<details>
<summary>Which values count as false?</summary>

`False`, `None`, zero, and anything empty. Your own class can decide with `__bool__` or `__len__`.

</details>

<details>
<summary>What is the difference between <code>append</code> and <code>extend</code>?</summary>

`append` adds one item. `extend` adds every item from another collection. `[1].append([2])` gives `[1, [2]]`.

</details>

<details>
<summary>What is the difference between <code>sort</code> and <code>sorted</code>?</summary>

`items.sort()` changes the list and returns `None`. `sorted(items)` returns a new list, and works for anything you can loop over. Both keep equal items in order ("stable").

</details>

<details>
<summary>Are dictionaries ordered?</summary>

Yes, since Python 3.7 they keep the order in which you added the keys. They aren't sorted.

</details>

<details>
<summary>What are <code>*args</code> and <code>**kwargs</code>?</summary>

In a `def`, they collect extra positional and named arguments. In a call, the stars unpack a list and a dictionary. [More](python_functions.md#4-control-how-arguments-are-passed)

</details>

<details>
<summary>How do you handle an error?</summary>

`try` with an `except` that names the expected error, around as few lines as possible. Let the others show. [More](python_errors_debugging.md#3-catch-an-error)

</details>

<details>
<summary>What does <code>if __name__ == &quot;__main__&quot;</code> do?</summary>

The code below it runs only when you start the file itself, not when another file imports it. [More](python_modules_packages.md#2-run-a-file-or-import-it)

</details>

<details>
<summary>What is a virtual environment for?</summary>

Each project gets its own libraries and versions, so projects can't break each other. [More](python_basics.md#2-run-python)

</details>

<details>
<summary>What does <code>with</code> do?</summary>

It prepares something, and cleans up at the end, even after an error. A file is closed, a lock is released. [More](python_decorators_context_managers.md#6-how-with-works)

</details>

---

## 3. Functions and classes

<details>
<summary>Why is a list a bad default value?</summary>

It is created once, when Python reads the `def`, and every call shares it. Use `None`, and create the list inside. [More](python_functions.md#3-default-values-and-the-shared-list)

</details>

<details>
<summary>What is a closure?</summary>

A function that remembers variables of the function around it. It keeps the variable, not its value at that time. [More](python_functions.md#6-closures)

</details>

<details>
<summary>What is a decorator? Where did you use one?</summary>

A function that takes a function and returns a new one with extra behavior: logging, timing, retries, caching, access checks. [More](python_decorators_context_managers.md#2-how-a-decorator-works)

</details>

<details>
<summary>What is a generator, and when do you use it?</summary>

A function with `yield`. It gives one result at a time, so you can work through more data than fits in memory. It works only once. [More](python_iterators_generators.md#4-generators)

</details>

<details>
<summary>Iterable or iterator?</summary>

You can loop over an iterable, and it can give a new iterator each time. An iterator gives the next item with `next()`, and is used up at the end. [More](python_iterators_generators.md#3-what-a-for-loop-really-does)

</details>

<details>
<summary><code>@classmethod</code>, <code>@staticmethod</code> or a normal method?</summary>

A normal method gets the object (`self`). A class method gets the class (`cls`), and often creates objects: `Order.from_json(text)`. A static method gets neither. It is a normal function that lives in the class. [More](python_oop.md)

</details>

<details>
<summary>What does <code>super()</code> do?</summary>

It calls the next class in the method resolution order. With one parent, that is the parent. With several, it may be a sibling. [More](python_internals.md#6-how-python-finds-an-attribute)

</details>

<details>
<summary>Inheritance or composition?</summary>

Composition first: an object **has** a helper, and you can swap it. Use inheritance when it really **is** a special kind of the parent, and can always take its place. [More](python_oop.md)

</details>

<details>
<summary>When do you use a dataclass?</summary>

For a class that mainly holds data. You get `__init__`, `__repr__` and `==`. `frozen=True` stops changes, and makes it usable as a key when its fields are hashable. [More](python_oop.md#14-dataclasses)

</details>

<details>
<summary><code>__str__</code> or <code>__repr__</code>?</summary>

`__str__` is for users. `__repr__` is for programmers, in logs and the debugger. If you write only one, write `__repr__`: `print` uses it too.

</details>

<details>
<summary>Abstract base class or Protocol?</summary>

With an ABC, a class must inherit, and Python refuses to create an object with a missing method. A Protocol accepts any class with the right methods, and a type checker checks it. [More](python_type_hints.md#5-describe-what-an-object-can-do)

</details>

---

## 4. How Python works

<details>
<summary>Is Python compiled or interpreted?</summary>

Both: CPython compiles to bytecode, and an interpreter runs it. [More](python_internals.md#1-from-your-file-to-a-running-program)

</details>

<details>
<summary>What is the GIL?</summary>

A lock that lets only one thread at a time run Python code. Threads still help when they wait. For calculations, use processes. Since 3.14 there is an officially supported build without it. [More](python_internals.md#5-the-gil)

</details>

<details>
<summary>How does Python manage memory?</summary>

It counts references, and frees an object at zero. A garbage collector finds circles. [More](python_internals.md#4-memory)

</details>

<details>
<summary>Why must a dictionary key be hashable?</summary>

Python uses the hash to find the place. If the key could change, Python would look in the wrong place. [More](python_internals.md#3-how-a-dictionary-finds-a-key)

</details>

<details>
<summary>Do type hints change how a program runs?</summary>

No. Python doesn't check them. Editors, type checkers and some libraries use them. [More](python_type_hints.md#1-what-hints-do-and-what-they-dont)

</details>

<details>
<summary>What happens when you import a module twice?</summary>

It runs once, and is kept in `sys.modules`. The second import returns the same object. [More](python_internals.md#7-what-happens-on-import)

</details>

---

## 5. Real work

<details>
<summary>Threads, processes or asyncio?</summary>

Waiting: threads, or asyncio for thousands of connections. Calculating: processes. [More](python_concurrency.md#1-which-one-should-i-use)

</details>

<details>
<summary>How do you process a file of 50 GB?</summary>

Line by line, or in pieces, with a generator. Keep only running results in memory. If you must sort or join, use a database or a tool for large data. [More](python_files_data.md#6-large-files)

</details>

<details>
<summary>How do you store money?</summary>

`Decimal` made from text, or whole cents. Never a float. Round once, at the end, with the rule that the business wants. [More](python_basics.md#3-values-and-numbers)

</details>

<details>
<summary>How do you store times?</summary>

In UTC, with a time zone, and convert only to show them. For a future meeting, also store the place's zone, such as `Europe/Berlin`, because the rules can change. [More](python_stdlib_toolbox.md#3-dates-and-time-zones)

</details>

<details>
<summary>A program is slow. What do you do?</summary>

Measure with real data. Improve the slowest part: do less, use a better data structure, then a library, then concurrency. Measure again. [More](python_performance.md#1-the-order-that-works)

</details>

<details>
<summary>How do you decide what to test?</summary>

The normal case, the edges, empty and wrong input, and every bug that was fixed. [More](python_testing.md#2-what-should-i-test)

</details>

<details>
<summary>When do you use a mock, and when not?</summary>

At the edge: the internet, the clock, a payment service. Not for your own logic, because then the test only checks the mock. [More](python_testing.md#4-replace-something-you-cant-pass-in)

</details>

<details>
<summary>How do you keep passwords out of the code?</summary>

In environment variables or a secret manager, never in git or in logs. If one was ever committed, change it: deleting it from the file isn't enough.

</details>

<details>
<summary>How do you prevent SQL injection?</summary>

Pass values separately, with placeholders. Never build SQL from text that a user typed. [More](python_stdlib_toolbox.md#9-a-small-database)

</details>

---

## 6. Senior questions

There is no single right answer. The interviewer wants to hear the choices that you compare.

<details>
<summary>How would you make a job safe to run twice?</summary>

Give each item a key, and store by that key, so that a second run replaces and doesn't add. Or write the result first, and mark the item as done in the same transaction.

</details>

<details>
<summary>A service that you call is sometimes slow or down. What do you do?</summary>

A timeout on every call. A few retries with growing waits, only for actions that are safe to repeat. After many failures, stop calling for a while (a **circuit breaker**). Decide what users see meanwhile. [Example](python_errors_debugging.md#5-keep-going-after-a-bad-item)

</details>

<details>
<summary>How would you add types and tests to a large old project?</summary>

Not everything at once. First tests around the part that you must change, then hints for the functions that others call. Let CI check new code strictly and old code loosely, and tighten it folder by folder.

</details>

<details>
<summary>Which design pattern did you use last, and was it worth it?</summary>

Name the problem first, then the pattern, then the price: more files, more to read. In Python, a function or a dictionary often replaces a class. [Patterns](python_design_patterns.md)

</details>

---

## 7. What does it print?

Interviewers like these. Decide first, then open the answer.

```python
# 1
def add(item, items=[]):
    items.append(item)
    return items
print(add(1), add(2))

# 2
print([f() for f in [lambda: n for n in range(3)]])

# 3
x = [1, 2, 3]
y = x
y += [4]
print(x)

# 4
print(bool("False"), bool([0]), 0 == False)

# 5
a, b = 1, 2
a, b = b, a + b
print(a, b)

# 6
print("a,b,".split(","), "a  b".split(), "a  b".split(" "))

# 7
g = (n for n in [1, 2, 3])
print(2 in g, list(g))

# 8
print(round(0.5), round(1.5), -7 // 2, int(-3.5))
```

<details>
<summary>Answers</summary>

```python
def add(item, items=[]):
    items.append(item)
    return items


print(add(1), add(2))                                   # one shared list
print([f() for f in [lambda: n for n in range(3)]])     # n is read later
x = [1, 2, 3]
y = x
y += [4]                                                # changes the same list
print(x)
print(bool("False"), bool([0]), 0 == False)             # text that isn't empty is true
a, b = 1, 2
a, b = b, a + b                                         # the right side is worked out first
print(a, b)
print("a,b,".split(","), "a  b".split(), "a  b".split(" "))
g = (n for n in [1, 2, 3])
print(2 in g, list(g))                                  # "in" already used up 1 and 2
print(round(0.5), round(1.5), -7 // 2, int(-3.5))       # to even; down; towards zero
```

Output:

```text
[1, 2] [1, 2]
[2, 2, 2]
[1, 2, 3, 4]
True True True
2 3
['a', 'b', ''] ['a', 'b'] ['a', '', 'b']
True [3]
0 2 -4 -3
```

</details>

---

## 8. Small tasks to write by hand

1. Reverse the words in a sentence.
2. Remove repeats from a list, and keep the order.
3. Find the most common word, and ignore capitals.
4. Write your own `cache` decorator.
5. Merge two sorted lists without `sorted`.

<details>
<summary>Answers</summary>

```python
from collections import Counter
from functools import wraps


def reverse_words(text):
    return " ".join(reversed(text.split()))


def unique(items):
    return list(dict.fromkeys(items))


def most_common_word(text):
    return Counter(text.lower().split()).most_common(1)[0][0]


def cached(func):
    results = {}

    @wraps(func)
    def wrapper(*args):
        if args not in results:
            results[args] = func(*args)
        return results[args]
    return wrapper


def merge(a, b):
    result, i, j = [], 0, 0
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:
            result.append(a[i])
            i += 1
        else:
            result.append(b[j])
            j += 1
    return result + a[i:] + b[j:]          # one of the two is empty


@cached
def square(n):
    print("working")
    return n * n


print(reverse_words("one two three"), unique([3, 1, 3, 2]), most_common_word("Tea tea milk"))
print(square(4), square(4))
print(merge([1, 4, 6], [2, 4]))
```

Output:

```text
three two one [3, 1, 2] tea
working
16 16
[1, 2, 4, 4, 6]
```

</details>

---

More: [algorithm patterns](python_algorithms_interview.md) · [reference guide](notes/python_interview_reference_guide.md) · [interview supplement](interview-prep-supplement.md), with system design and questions about teamwork

Back to [Start here](START_HERE.md)
