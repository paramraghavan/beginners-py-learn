# Errors and Debugging in Python

How to read an error, handle the ones you expect, and find the cause of the ones you don't.
**Requires Python 3.11 or later.** Every example runs on its own.

| You are | Read |
|---|---|
| New to Python | Sections 1 and 2, then [Python 101, topic 7](https://paramraghavan.github.io/sparksql-awsglue/python-101.html#py-exceptions) |
| Stuck on an error right now | [Look up a message](#2-look-up-a-message), then [find the cause](#6-find-the-cause-of-a-bug) |
| Preparing for an interview | Sections [3](#3-catch-an-error), [4](#4-raise-an-error) and [9](#9-explain-it-aloud) |

## Contents

1. [Read an error message](#1-read-an-error-message)
2. [Look up a message](#2-look-up-a-message)
3. [Catch an error](#3-catch-an-error)
4. [Raise an error](#4-raise-an-error)
5. [Keep going after a bad item](#5-keep-going-after-a-bad-item)
6. [Find the cause of a bug](#6-find-the-cause-of-a-bug)
7. [Check before you finish](#7-check-before-you-finish)
8. [Practice](#8-practice)
9. [Explain it aloud](#9-explain-it-aloud)

---

## 1. Read an error message

This program stops with an error. The message is called a **traceback**:

```python
def average(numbers):
    return sum(numbers) / len(numbers)


def report(name, scores):
    return f"{name}: {average(scores):.1f}"


print(report("Mia", [7, 9]))
print(report("Raj", []))
```

Output:

```text
Mia: 8.0
Traceback (most recent call last):
  File "report.py", line 10, in <module>
    print(report("Raj", []))
          ~~~~~~^^^^^^^^^^^
  File "report.py", line 6, in report
    return f"{name}: {average(scores):.1f}"
                      ~~~~~~~^^^^^^^^
  File "report.py", line 2, in average
    return sum(numbers) / len(numbers)
           ~~~~~~~~~~~~~^~~~~~~~~~~~~~
ZeroDivisionError: division by zero
```

Read it **from the bottom up**:

1. **The last line says what happened**: a division by zero.
2. **The lines above it say where**: line 2, in `average`.
3. **Go up one step at a time** to see who called it, and with what. The cause is on line 10: an empty list.

The line that fails is often not the line you must fix. If the path goes through a library, look for the lowest line that is in **your** file.

---

## 2. Look up a message

| Message | Usual cause | What to do |
|---|---|---|
| `SyntaxError` | A missing bracket, quote or colon | Look at the line shown, and the one before it |
| `IndentationError` | Wrong spaces at the start of a line | Use 4 spaces. Don't mix in tabs |
| `NameError: name 'x' is not defined` | A typo, or used too early | Check the spelling and the order |
| `ModuleNotFoundError` | Not installed in **this** Python | `python -m pip install NAME`, with `.venv` active |
| `'NoneType' object has no attribute …` | A function returned `None` | Find the function without a `return`, or the search that found nothing |
| `'NoneType' object is not subscriptable` | The same, with `[…]` | The same |
| `can only concatenate str (not "int") to str` | Text + number | Use an f-string |
| `invalid literal for int()` | The text isn't a whole number | Print it with `repr()`. Look for spaces |
| `list index out of range` | The list is shorter than you think | Print `len(items)` |
| `KeyError: 'age'` | No such key | Print the keys, or use `.get("age")` |
| `unhashable type: 'list'` | A list as a key or in a set | Use a tuple |
| `'list' object is not callable` | You named a variable `list` or `str` | Rename it |
| `takes 1 positional argument but 2 were given` | A method without `self`, or an extra argument | Compare the call with the `def` line |
| `cannot access local variable` | A function assigns to a global name | [Pass the value in](python_functions.md#5-where-python-looks-for-a-name) |
| `UnicodeDecodeError` | The wrong encoding | Open the file with the right `encoding=` |
| `maximum recursion depth exceeded` | A function calls itself without an end | Add the case that stops it |
| `cannot import name …` | A typo, a file named like a library, or a circular import | [Imports](python_modules_packages.md#6-fix-import-problems) |

---

## 3. Catch an error

```python
prices = {"tea": 4, "cake": 6}


def cost(item, how_many):
    try:
        total = prices[item] * int(how_many)
    except KeyError:
        return f"no {item!r} here"
    except ValueError as error:
        return f"bad number: {error}"
    else:
        return total                # only if there was no error
    finally:
        print("checked", item)      # always


print(cost("tea", "3"))
print(cost("pizza", "1"))
print(cost("cake", "two"))
```

Output:

```text
checked tea
12
checked pizza
no 'pizza' here
checked cake
bad number: invalid literal for int() with base 10: 'two'
```

| Part | Runs | Use it for |
|---|---|---|
| `try` | First | The one or two lines that may fail |
| `except` | If the named error happens | Handling it |
| `else` | If there was no error | The next step, which you don't want to protect |
| `finally` | Always | Cleaning up. For files, use `with` instead |

**Watch out:**

- **Name the error.** `except Exception:` also hides your own typos. `except:` alone even catches Ctrl+C.
- Don't write `except …: pass` without a comment that says why.
- Put the special error before the general one. Python uses the first match.
- Don't `return` in `finally`. It hides errors, and Python 3.14 and later warn about it.

### Check first, or just try?

| | Name | Good for |
|---|---|---|
| Check first | LBYL, "look before you leap" | Simple values: `if items:` |
| Just try | EAFP, "easier to ask forgiveness than permission" | Files and networks, because they can change between your check and your next line |

---

## 4. Raise an error

If a function can't do its job, say so. Don't return a wrong answer.

```python
class ShopError(Exception):
    """The parent of all errors in this program."""


class OutOfStock(ShopError):
    def __init__(self, item, left):
        super().__init__(f"{item}: only {left} left")
        self.item = item
        self.left = left


def order(stock, item, how_many):
    if how_many < 1:
        raise ValueError(f"how_many must be 1 or more, not {how_many}")
    if stock[item] < how_many:
        raise OutOfStock(item, stock[item])
    return stock[item] - how_many


try:
    order({"tea": 2}, "tea", 5)
except ShopError as error:                 # catches every ShopError
    print(type(error).__name__, "-", error, "-", error.left)
```

Output:

```text
OutOfStock - tea: only 2 left - 2
```

| Raise | When |
|---|---|
| `ValueError` | The right type, but a wrong value |
| `TypeError` | The wrong type |
| `KeyError`, `LookupError` | Something isn't there |
| Your own class | Callers must be able to tell it from other errors |

### Keep the cause

```python
def read_age(record):
    try:
        return int(record["age"])
    except (KeyError, ValueError) as error:
        raise ValueError(f"no usable age in {record}") from error


try:
    read_age({"age": "ten"})
except ValueError as error:
    error.add_note("while reading row 7")       # more detail, for whoever reads it
    print(error)
    print("cause:", repr(error.__cause__))
    print("notes:", error.__notes__)
```

Output:

```text
no usable age in {'age': 'ten'}
cause: ValueError("invalid literal for int() with base 10: 'ten'")
notes: ['while reading row 7']
```

`raise` alone, inside `except`, passes on the same error.

---

## 5. Keep going after a bad item

Put the `try` **inside** the loop. Keep the good items, and report the bad ones:

```python
def to_numbers(texts):
    good, bad = [], []
    for position, text in enumerate(texts, start=1):
        try:
            good.append(float(text))
        except ValueError as error:
            bad.append((position, str(error)))
    return good, bad


good, bad = to_numbers(["2.5", "free", "4"])
print(good)
print(bad)
```

Output:

```text
[2.5, 4.0]
[(2, "could not convert string to float: 'free'")]
```

### Try again after a temporary problem

```python
import time


def with_retries(action, tries=3, wait=0.01):
    for attempt in range(1, tries + 1):
        try:
            return action()
        except ConnectionError as error:
            if attempt == tries:
                raise                              # give up: pass the error on
            print(f"try {attempt}: {error}")
            time.sleep(wait * 2 ** (attempt - 1))  # wait longer each time


answers = [ConnectionError("busy"), ConnectionError("busy"), "data"]


def download():
    answer = answers.pop(0)
    if isinstance(answer, Exception):
        raise answer
    return answer


print(with_retries(download))
```

Output:

```text
try 1: busy
try 2: busy
data
```

Repeat only what is safe to do twice. Reading is safe. Sending a payment isn't.

---

## 6. Find the cause of a bug

No error message, but a wrong result? Work in small steps:

1. **Repeat it.** Find the smallest input that shows the problem.
2. **Say what you expected**, and what you got.
3. **Look at the real values.** Don't guess.
4. **Halve the search.** Is the value still right in the middle? Then the bug is after that point.
5. **Change one thing at a time.**
6. **Write a test**, so that the bug stays away.

```python
def average_of_positive(numbers):
    total = sum(n for n in numbers if n > 0)
    print(f"{total=} {len(numbers)=}")         # shows the name and the value
    return total / len(numbers)


print(average_of_positive([4, -2, 6]))
```

Output:

```text
total=10 len(numbers)=3
3.3333333333333335
```

You expected 5. The total is right, but the function divides by 3: it also counts the negative number.

### Use the debugger

Write `breakpoint()` where you want to stop, and run the file. In VS Code or PyCharm, click next to the line number instead.

| Type | Does |
|---|---|
| `p total` | Shows a value |
| `n` | Runs the next line |
| `s` | Steps into a function |
| `c` | Continues to the next stop |
| `w` | Shows who called this function |
| `u`, `d` | Go up or down in that list |
| `q` | Quits |

After a crash, `python -m pdb -c continue shop.py` stops at the line that failed.

### `print` or `logging`?

`print` is fine while you look for a bug. A program that runs on its own needs a log, with a time and a level: see [logging](python_stdlib_toolbox.md#7-logs).

---

## 7. Check before you finish

- Does every `except` name the errors it expects?
- Is the `try` part only one or two lines long?
- Does your message show the value that was wrong?
- Did you remove `breakpoint()` and the debug prints?
- Are passwords and personal data kept out of messages and logs?

---

## 8. Practice

1. Write `safe_divide(a, b)`: it returns `None` when `b` is 0. Any other error must still show.
2. This function always says "not a number", even for `"42"`. Why? Fix it.
   `try: return int(txet)` / `except Exception: return "not a number"`
3. In which order do these print? `try: print(1); int("x"); print(2)` / `except ValueError: print(3)` / `else: print(4)` / `finally: print(5)`

<details>
<summary>Answers</summary>

```python
def safe_divide(a, b):
    try:
        return a / b
    except ZeroDivisionError:
        return None


def to_number(text):
    try:
        return int(text)
    except ValueError:
        return "not a number"


print(safe_divide(6, 3), safe_divide(1, 0))
print(to_number("42"), to_number("ten"))

try:
    print(1)
    int("x")
    print(2)
except ValueError:
    print(3)
else:
    print(4)
finally:
    print(5)
```

Output:

```text
2.0 None
42 not a number
1
3
5
```

In question 2, `txet` is a typo. It raises a `NameError`, and `except Exception` hides it. `except ValueError` shows it at once.

</details>

---

## 9. Explain it aloud

<details>
<summary>What is the difference between <code>else</code> and <code>finally</code>?</summary>

`else` runs only if there was no error. `finally` always runs, even after `return` or an error that nobody caught.

</details>

<details>
<summary>What does <code>raise … from error</code> add?</summary>

It keeps the original error as the cause, so the traceback shows both. `from None` hides it.

</details>

<details>
<summary>When would you create your own exception class?</summary>

When callers must handle this problem differently from others. Give all errors in a package one parent, so that a caller can catch them together.

</details>

<details>
<summary>What is <code>assert</code> for?</summary>

For things that must be true if your own code is right, and for tests. Don't check input with it: `python -O` turns asserts off.

</details>

---

Docs: [errors and exceptions](https://docs.python.org/3/tutorial/errors.html) · [all built-in exceptions](https://docs.python.org/3/library/exceptions.html) · [pdb](https://docs.python.org/3/library/pdb.html)

Next: [Files and data](python_files_data.md) · Back to [Start here](START_HERE.md)
