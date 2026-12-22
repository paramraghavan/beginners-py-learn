# Python Basics: Run Code, Values, Text, Decisions and Loops

The first steps in Python, plus the small details that still catch experienced developers.
**Requires Python 3.11 or later.** Every example runs on its own.

| You are | Read |
|---|---|
| New to Python | [Python 101, topics 1 to 4](https://paramraghavan.github.io/sparksql-awsglue/python-101.html#py-setup) for slow, step-by-step lessons. Use this page to review and practice |
| Coming from another language | [Jump to a task](#1-jump-to-a-task), then the "Watch out" notes |
| Preparing for an interview | Sections [4](#4-names-and-objects), [7](#7-loops) and [9](#9-practice) |

## Contents

1. [Jump to a task](#1-jump-to-a-task)
2. [Run Python](#2-run-python)
3. [Values and numbers](#3-values-and-numbers)
4. [Names and objects](#4-names-and-objects)
5. [Text](#5-text)
6. [Decisions](#6-decisions)
7. [Loops](#7-loops)
8. [Check before you finish](#8-check-before-you-finish)
9. [Practice](#9-practice)
10. [Explain it aloud](#10-explain-it-aloud)

---

## 1. Jump to a task

| I want to | Write | More |
|---|---|---|
| Run a file | `python hello.py` | [2](#2-run-python) |
| Make a private place for a project's libraries | `python -m venv .venv` | [2](#2-run-python) |
| Turn text into a number | `int("42")`, `float("2.5")` | [3](#3-values-and-numbers) |
| Divide and round down, or get the remainder | `17 // 5`, `17 % 5` | [3](#3-values-and-numbers) |
| Work with money | `Decimal("0.10")` | [3](#3-values-and-numbers) |
| Check for "nothing" | `x is None` | [4](#4-names-and-objects) |
| Put values into text | `f"{name}: {price:.2f}"` | [5](#5-text) |
| Choose between two values | `a if test else b` | [6](#6-decisions) |
| Loop with a position | `enumerate(items, start=1)` | [7](#7-loops) |
| Loop over two lists together | `zip(a, b, strict=True)` | [7](#7-loops) |
| Search, and know when nothing was found | `for` … `else` | [7](#7-loops) |

---

## 2. Run Python

| Way | How | Good for |
|---|---|---|
| A file | `python hello.py` | Real programs |
| One line | `python -c "print(2 + 2)"` | A quick check |
| The prompt | `python`, then type after `>>>` | Trying things out |
| A module | `python -m json.tool data.json` | Tools that come with Python |
| A notebook | Jupyter, Google Colab, VS Code | Data and charts |

On a Mac or Linux, the command may be `python3`. On Windows, it may be `py`.

**Give each project its own environment.** Then two projects can use different versions of the same library.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install requests
```

**uv** is a newer tool that does the same jobs, and installs Python too. Many teams use it:

| Job | venv and pip | uv |
|---|---|---|
| Start a project | Make the folder and `.venv` yourself | `uv init my-app` |
| Add a library | `python -m pip install requests` | `uv add requests` |
| Run a file | Activate `.venv`, then `python main.py` | `uv run main.py` |
| Install what a project needs | `python -m pip install -r requirements.txt` | `uv sync` |

New to Python? Learn `venv` and `pip` first, because most tutorials use them.

Something doesn't start? See [Check my Python setup](../quick101/setup-and-debugging/check-my-python-setup.md).

---

## 3. Values and numbers

| Type | Holds | Example |
|---|---|---|
| `int` | A whole number of any size | `42`, `1_000_000` |
| `float` | A number with a decimal point | `3.14`, `2e6` |
| `str` | Text | `"hello"` |
| `bool` | `True` or `False` | `5 > 3` |
| `NoneType` | "No value" | `None` |

```python
print(7 / 2, 7 // 2, 7 % 2, 2 ** 10)
print(-7 // 2, -7 % 2)              # // rounds down, away from zero for negatives
print(divmod(137, 60))              # 2 hours and 17 minutes
print(int("42") + 1, float("2.5"))
print(int(3.9), round(3.9))         # int() cuts off, round() rounds
print(True + True)                  # a bool is also an int
```

Output:

```text
3.5 3 1 1024
-4 1
(2, 17)
43 2.5
3 4
2
```

### Decimals aren't always exact

```python
import math
from decimal import ROUND_HALF_UP, Decimal

print(0.1 + 0.2, 0.1 + 0.2 == 0.3)
print(math.isclose(0.1 + 0.2, 0.3))         # compare floats like this

print(Decimal("0.1") + Decimal("0.2"))      # exact
print(Decimal(0.1))                         # wrong: made from a float

print(round(2.5), round(3.5))               # halfway goes to the even number
print(Decimal("2.665").quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
```

Output:

```text
0.30000000000000004 False
True
0.3
0.1000000000000000055511151231257827021181583404541015625
2 4
2.67
```

**Watch out:**

- Never use `float` for money. Use `Decimal` made from text, or whole cents in an `int`.
- `round(2.5)` is 2, not 3. For school-style rounding, use `Decimal` with `ROUND_HALF_UP`.
- `input()` always returns text. Convert it before you calculate.

---

## 4. Names and objects

A variable is a **name tag on an object**, not a box. `b = a` adds a second tag. It copies nothing.

```python
a = [1, 2]
b = a                 # a second name for the same list
b.append(3)
print(a, a is b)

x = "hi"
y = x
x = x + "!"           # a new string: y keeps the old one
print(x, y)

first, *rest = [10, 20, 30]     # take values apart
low, high = 5, 1
low, high = high, low           # swap
print(first, rest, low, high)
```

Output:

```text
[1, 2, 3] True
hi! hi
10 [20, 30] 1 5
```

| Compare | Asks | Use it for |
|---|---|---|
| `==` | Do they have the same value? | Almost everything |
| `is` | Are they the same object? | `None` only: `if x is None:` |

**Watch out:**

- `is` can seem to work for small numbers and short text, because Python reuses some objects. Don't rely on it.
- Write `if ready:`, not `if ready == True:` or `if ready is True:`.
- Don't name a variable `list`, `str`, `sum`, `id` or `input`. You lose the built-in one.

More: [names and copies](python_collections.md#7-names-and-copies) · [how Python works](python_internals.md)

---

## 5. Text

```python
name, price = "tea", 1234.5
print(f"{name:<6}|{name:>6}|{name:^6}|")      # left, right, center
print(f"{price:,.2f} {0.256:.1%} {7:03d}")
print(f"{name=} {price=}")                    # name and value: good for debugging

text = "PYTHON"
print(text[0], text[-1], text[1:4], text[::-1])
print(" a, b ,c ".strip().split(","))
print([part.strip() for part in " a, b ,c ".split(",")])
print("cat" in "concatenate", "photo.jpg".removesuffix(".jpg"))
```

Output:

```text
tea   |   tea| tea  |
1,234.50 25.6% 007
name='tea' price=1234.5
P N YTH NOHTYP
['a', ' b ', 'c']
['a', 'b', 'c']
True photo
```

A string never changes. `name.upper()` returns a **new** string, so store it: `name = name.upper()`.

### Text and bytes

A `str` holds characters. Files and networks hold `bytes`. An **encoding** is the rule that turns one into the other. Use UTF-8.

```python
import unicodedata

word = "café"
data = word.encode("utf-8")
print(data, len(word), len(data))       # 4 characters, 5 bytes
print(data.decode("utf-8"))

one = "é"                               # one character
two = "e\u0301"                         # e, then a separate accent
print(one == two, len(one), len(two))
print(unicodedata.normalize("NFC", two) == one)

print("Straße".casefold() == "STRASSE".casefold())    # compare, ignore capitals
```

Output:

```text
b'caf\xc3\xa9' 4 5
café
False 1 2
True
True
```

**Watch out:** two texts can look the same and still differ. Before you compare names from different systems, use `unicodedata.normalize("NFC", text)`.

More: [Strings, regular expressions and dates](python_strings_regex_dates.md)

---

## 6. Decisions

```python
age = 15
if age < 4:
    price = 0
elif age < 18:
    price = 6
else:
    price = 10
print(price)

print("child" if age < 18 else "adult")      # choose a value in one line
print(13 <= age <= 19)                        # two comparisons at once

for value in [0, "", [], None, "0", [0]]:
    print(repr(value), bool(value))
```

Output:

```text
6
child
True
0 False
'' False
[] False
None False
'0' True
[0] True
```

These count as **false**: `False`, `None`, zero, and anything empty. Everything else counts as true, even `"0"` and `[0]`.

`and` and `or` return one of the values, not always `True` or `False`:

```python
print("" or "guest", "Mia" or "guest")
print(0 or 10)                      # careful: 0 may be a real answer

limit = 0
print(10 if limit is None else limit)     # asks only about None
```

Output:

```text
guest Mia
10
0
```

### `match`: compare the shape of a value

```python
def describe(command):
    match command.split():
        case ["quit" | "exit"]:
            return "bye"
        case ["move", direction]:
            return f"moving {direction}"
        case ["add", *numbers] if numbers:
            return sum(int(n) for n in numbers)
        case _:
            return "unknown"


print(describe("exit"), describe("move left"), describe("add 2 3"), describe("add"), sep=" | ")
```

Output:

```text
bye | moving left | 5 | unknown
```

**Watch out:** `if color == "red" or "blue":` is always true. Write `if color in ("red", "blue"):`.

---

## 7. Loops

```python
print(list(range(5)), list(range(2, 10, 3)), list(range(3, 0, -1)))

names = ["Mia", "Raj"]
scores = [12, 9]
for position, name in enumerate(names, start=1):
    print(position, name)
for name, score in zip(names, scores, strict=True):    # strict: an error if the lengths differ
    print(name, score)

n = 27
steps = 0
while n != 1:                       # you don't know how many rounds it takes
    n = n // 2 if n % 2 == 0 else 3 * n + 1
    steps += 1
print(steps)
```

Output:

```text
[0, 1, 2, 3, 4] [2, 5, 8] [3, 2, 1]
1 Mia
2 Raj
Mia 12
Raj 9
111
```

| Word | Does |
|---|---|
| `break` | Leaves the loop |
| `continue` | Goes to the next round |
| `else` after a loop | Runs only if the loop ended **without** `break` |

```python
def first_factor(n):
    for divisor in range(2, int(n ** 0.5) + 1):
        if n % divisor == 0:
            print(n, "=", divisor, "x", n // divisor)
            break
    else:                               # no break: nothing was found
        print(n, "is prime")


first_factor(91)
first_factor(97)
```

Output:

```text
91 = 7 x 13
97 is prime
```

**Watch out:** don't add or remove items while you loop over a list. Python skips some:

```python
numbers = [2, 4, 6, 7]
for n in numbers:
    if n % 2 == 0:
        numbers.remove(n)
print(numbers)                                    # 4 is still there

numbers = [2, 4, 6, 7]
print([n for n in numbers if n % 2 == 1])         # build a new list instead
```

Output:

```text
[4, 7]
[7]
```

---

## 8. Check before you finish

- Did you convert `input()` before you did math?
- Is there a `float` near money? Change it to `Decimal`.
- Does `range()` stop where you expect? It leaves out the last number.
- Can the `while` loop end? Something inside must change the condition.
- What happens with an empty text, an empty list, 0 and a negative number?

---

## 9. Practice

Try each one before you open the answer.

1. Turn 7,384 seconds into `2:03:04`.
2. Print the numbers 1 to 15. Print `Fizz` instead if 3 divides the number, `Buzz` if 5 does, and `FizzBuzz` if both do.
3. Print a triangle of stars, 4 rows high.
4. Write `digits_sum(n)`: for 1234 it returns 10. Make it work for negative numbers.
5. What does `print([] == False, bool([]) == False, not [])` show, and why?

<details>
<summary>Answers</summary>

```python
minutes, seconds = divmod(7384, 60)
hours, minutes = divmod(minutes, 60)
print(f"{hours}:{minutes:02d}:{seconds:02d}")

for n in range(1, 16):
    word = "Fizz" * (n % 3 == 0) + "Buzz" * (n % 5 == 0)
    print(word or n, end=" ")
print()

for row in range(1, 5):
    print("*" * row)


def digits_sum(n):
    return sum(int(digit) for digit in str(abs(n)))


print(digits_sum(1234), digits_sum(-56))
print([] == False, bool([]) == False, not [])
```

Output:

```text
2:03:04
1 2 Fizz 4 Buzz Fizz 7 8 Fizz Buzz 11 Fizz 13 14 FizzBuzz 
*
**
***
****
10 11
False True True
```

An empty list **counts as** false, but it isn't **equal** to `False`.

</details>

**Small project:** write a number guessing game. The program picks a number from 1 to 100 with `random.randint(1, 100)`, and answers "higher" or "lower" until the guess is right. Then print the number of guesses. Handle an answer that isn't a number.

---

## 10. Explain it aloud

Answer in two or three sentences, then open.

<details>
<summary>What is the difference between <code>==</code> and <code>is</code>?</summary>

`==` compares values. `is` asks whether two names point to the same object. Use `is` for `None`.

</details>

<details>
<summary>Why is <code>0.1 + 0.2</code> not equal to <code>0.3</code>?</summary>

A float is stored in binary, and 0.1 has no exact binary form. The tiny errors show up in the sum. Compare with `math.isclose`, and use `Decimal` for money.

</details>

<details>
<summary>Is Python dynamically typed or strongly typed?</summary>

Both. The type belongs to the value and is checked while the program runs (dynamic). Python doesn't mix unrelated types silently, so `"1" + 1` is an error (strong).

</details>

---

Docs: [the tutorial](https://docs.python.org/3/tutorial/) · [built-in types](https://docs.python.org/3/library/stdtypes.html) · [decimal](https://docs.python.org/3/library/decimal.html) · [uv](https://docs.astral.sh/uv/)

Next: [Collections](python_collections.md) · Back to [Start here](START_HERE.md)
