# Testing and Code Quality in Python

How to know that your code works, and that it still works after the next change.
**Requires Python 3.11 or later**, and `pytest`: `python -m pip install pytest`

| You are | Read |
|---|---|
| New to testing | Sections 1 to 3. For slow, step-by-step lessons, see [Python 101, topic 13](https://paramraghavan.github.io/sparksql-awsglue/python-101.html#py-tests) |
| Looking for a pytest feature | [Which tool?](#5-which-pytest-tool) and [Python 101, topic 14](https://paramraghavan.github.io/sparksql-awsglue/python-101.html#py-pytest-deep) (fixtures, AWS, Spark) |
| Starting a project | Copy the [starter project](projects/starter-project/README.md), then [section 7](#7-check-every-change-automatically) |

## Contents

1. [Your first tests](#1-your-first-tests)
2. [What should I test?](#2-what-should-i-test)
3. [Make code easy to test](#3-make-code-easy-to-test)
4. [Replace something you can't pass in](#4-replace-something-you-cant-pass-in)
5. [Which pytest tool?](#5-which-pytest-tool)
6. [Code that is easy to read](#6-code-that-is-easy-to-read)
7. [Check every change automatically](#7-check-every-change-automatically)
8. [Check before you finish](#8-check-before-you-finish)
9. [Practice](#9-practice)
10. [Explain it aloud](#10-explain-it-aloud)

---

## 1. Your first tests

A test runs your code and checks the result with `assert`. The names of the file and the function start with `test_`.

`cart.py`:

```python
def total(items, discount=0):
    """Add up price * quantity, and take off the discount (0 to 1)."""
    if not 0 <= discount <= 1:
        raise ValueError(f"discount must be 0 to 1, not {discount}")
    return sum(item["price"] * item["quantity"] for item in items) * (1 - discount)
```

`test_cart.py`:

```python
import pytest

from cart import total


@pytest.fixture
def items():
    """Data that several tests need. Each test gets a new copy."""
    return [{"price": 4, "quantity": 2}, {"price": 6, "quantity": 1}]


def test_adds_price_times_quantity(items):
    result = total(items)          # do one thing
    assert result == 14            # check it


def test_empty_cart_costs_nothing():
    assert total([]) == 0


@pytest.mark.parametrize("discount, expected", [
    (0, 14),
    (0.5, 7),
    (1, 0),
])
def test_discount(items, discount, expected):
    assert total(items, discount) == expected


@pytest.mark.parametrize("discount", [-0.1, 1.1])
def test_impossible_discount(items, discount):
    with pytest.raises(ValueError, match="0 to 1"):
        total(items, discount)
```

```bash
python -m pytest -q
```

Output:

```text
.......                                                                  [100%]
7 passed in 0.01s
```

---

## 2. What should I test?

| Test | Example |
|---|---|
| The normal case | Two items in the cart |
| **The edges** | 0, 1, the limit itself, one more, one less |
| Nothing | An empty list, empty text, `None` |
| Wrong input | A negative price raises an error |
| Every bug you fix | First a test that fails, then the fix |

Test **what** a function does, not **how**. Then you can rewrite the inside, and the tests still help.

Don't test Python itself, a library, or code without decisions.

---

## 3. Make code easy to test

This is hard to test. The result depends on today's date, and on a file:

```python
def report():
    today = date.today()
    rows = json.loads(Path("orders.json").read_text(encoding="utf-8"))
    print(sum(r["price"] for r in rows if r["day"] == str(today)))
```

Split it. **Values in, result out.** Keep files, the internet, the clock and `print` at the edge:

```python
import json
from datetime import date
from pathlib import Path


def total_for(rows, day):                    # easy to test: no file, no clock
    return sum(row["price"] for row in rows if row["day"] == day.isoformat())


def main(path):                              # thin: only connects the parts
    rows = json.loads(Path(path).read_text(encoding="utf-8"))
    print(total_for(rows, date.today()))


rows = [{"day": "2026-07-01", "price": 4}, {"day": "2026-07-02", "price": 6}]
assert total_for(rows, date(2026, 7, 1)) == 4
print("ok")
```

Output:

```text
ok
```

If a function needs a service, pass it in. The test passes a simple fake:

```python
class FakeRates:
    def __init__(self, rate):
        self.rate = rate
        self.asked = []

    def get(self, currency):
        self.asked.append(currency)
        return self.rate


def in_currency(amount, currency, rates):
    return round(amount * rates.get(currency), 2)


rates = FakeRates(1.1)
assert in_currency(10, "USD", rates) == 11.0
assert rates.asked == ["USD"]
print("ok")
```

Output:

```text
ok
```

---

## 4. Replace something you can't pass in

`price_check.py`:

```python
import os


def download_price(item):
    raise RuntimeError("this would use the internet")


def message(item):
    return f"{item}: {download_price(item)} {os.environ['CURRENCY']}"
```

`test_price_check.py`:

```python
from unittest.mock import Mock

import pytest

import price_check


def test_message(monkeypatch):
    fake = Mock(return_value=4)
    monkeypatch.setattr(price_check, "download_price", fake)    # undone after the test
    monkeypatch.setenv("CURRENCY", "EUR")

    assert price_check.message("tea") == "tea: 4 EUR"
    fake.assert_called_once_with("tea")


def test_no_connection(monkeypatch):
    monkeypatch.setattr(price_check, "download_price", Mock(side_effect=ConnectionError))
    with pytest.raises(ConnectionError):
        price_check.message("tea")
```

```bash
python -m pytest -q test_price_check.py
```

Output:

```text
..                                                                       [100%]
2 passed in 0.00s
```

**Watch out:** replace the name **where it is used**, not where it was defined. If `shop.py` says `from price_check import download_price`, replace `shop.download_price`.

---

## 5. Which pytest tool?

| I want to | Use |
|---|---|
| Prepare data for several tests | `@pytest.fixture` |
| Clean up afterwards | `yield` in the fixture |
| Share fixtures between files | Put them in `conftest.py` |
| Run one test with many values | `@pytest.mark.parametrize` |
| Expect an error | `with pytest.raises(ValueError, match="…"):` |
| Compare decimals | `assert x == pytest.approx(0.3)` |
| Get an empty folder | The `tmp_path` fixture |
| Read what was printed, or the log | `capsys`, `caplog` |
| Change a setting or a function | `monkeypatch` |

| Command | Does |
|---|---|
| `python -m pytest -k discount` | Runs only tests with this word in the name |
| `python -m pytest -x` | Stops at the first failure |
| `python -m pytest --lf` | Runs only the tests that failed last time |
| `python -m pytest --pdb` | Opens the debugger at the failure |
| `python -m pytest --durations=5` | Shows the slowest tests |
| `python -m pytest --cov=src` | Shows which lines ran (install `pytest-cov`) |

**Watch out:** 100% coverage means that every line **ran**, not that every result was **checked**.

---

## 6. Code that is easy to read

| Instead of | Write |
|---|---|
| `d`, `tmp2`, `process()` | `days_left`, `load_orders()` |
| `if x > 86400:` | `if age > SECONDS_IN_A_DAY:` |
| Four levels of `if` | Return early for the special cases |
| A comment that says **what** | A better name. Keep comments for **why** |
| One function with "and" in its name | Two functions |

```python
def delivery_wrong(order):
    if order is not None:
        if order["paid"]:
            if order["total"] >= 50:
                return "free"
            else:
                return "5.00"
        else:
            return "not paid"
    else:
        return "no order"


FREE_FROM = 50


def delivery(order):
    if order is None:
        return "no order"
    if not order["paid"]:
        return "not paid"
    return "free" if order["total"] >= FREE_FROM else "5.00"


cases = [None, {"paid": False, "total": 9}, {"paid": True, "total": 50}, {"paid": True, "total": 9}]
print([delivery(c) for c in cases], [delivery(c) == delivery_wrong(c) for c in cases])
```

Output:

```text
['no order', 'not paid', 'free', '5.00'] [True, True, True, True]
```

---

## 7. Check every change automatically

| Tool | Finds |
|---|---|
| `ruff check` | Unused names, likely bugs, style |
| `ruff format` | Nothing: it formats the code, so that nobody argues about it |
| `mypy` or `pyright` | [Wrong types](python_type_hints.md) |
| `pytest` | Wrong results |
| `pip-audit` | Libraries with known security problems |

Put the settings in `pyproject.toml`:

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["src"]
addopts = "--strict-markers"

[tool.ruff]
line-length = 100

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP"]      # style, bugs, import order, common traps, newer syntax
```

Then run the same commands on every push. See [a GitHub Actions file in Python 101](https://paramraghavan.github.io/sparksql-awsglue/python-101.html#py-tests).

---

## 8. Check before you finish

- Does each test fail when you break the code on purpose? Try it once.
- Can the tests run in any order, without the internet, on another computer?
- Does each test check one thing, and does its name say what?
- Is there a test for each bug you fixed?

---

## 9. Practice

1. Write tests for `is_leap_year(year)`. Which four years must be in them?
2. Write `slug(title)`, which turns `"  Hello, World! "` into `"hello-world"`. Write the tests first.
3. This test never fails. Why? `def test_total(): total([]) == 0`

<details>
<summary>Answers</summary>

```python
import re


def is_leap_year(year):
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)


def slug(title):
    return "-".join(re.findall(r"[a-z0-9]+", title.lower()))


for year, expected in [(2023, False), (2024, True), (1900, False), (2000, True)]:
    assert is_leap_year(year) is expected

for title, expected in [("  Hello, World! ", "hello-world"), ("", ""), ("a--b", "a-b")]:
    assert slug(title) == expected
print("ok")
```

Output:

```text
ok
```

3. The `assert` is missing. The line compares, and throws the answer away.

</details>

**Small project:** add tests to a program you already have. Start with the function you trust least.

---

## 10. Explain it aloud

<details>
<summary>What is the difference between a unit test and an integration test?</summary>

A unit test checks one small part alone, and is fast. An integration test checks that parts work together, such as your code with a real database. You want many of the first, and some of the second.

</details>

<details>
<summary>What is a fixture?</summary>

A function that prepares something for a test. The test asks for it by naming it as a parameter. After a `yield`, it cleans up.

</details>

<details>
<summary>When is a mock a bad idea?</summary>

When it replaces your own logic, or copies how the code works inside. Then the test passes while the program is broken. Prefer real objects or simple fakes, and use mocks at the edge.

</details>

---

Docs: [pytest](https://docs.pytest.org/) · [unittest.mock](https://docs.python.org/3/library/unittest.mock.html) · [ruff](https://docs.astral.sh/ruff/)

Next: [How Python works](python_internals.md) · Back to [Start here](START_HERE.md)
