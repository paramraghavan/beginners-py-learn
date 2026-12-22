# Modules, Packages and Projects in Python

How to split a program into files, add libraries, and set up a project that works on another computer.
**Requires Python 3.11 or later.**

| You are | Read |
|---|---|
| New to Python | [Python 101, topic 9](https://paramraghavan.github.io/sparksql-awsglue/python-101.html#py-modules) first, then sections 1 to 3 here |
| Starting a project | Sections [3](#3-lay-out-a-project), [4](#4-describe-the-project-in-pyprojecttoml) and [5](#5-add-libraries) |
| Stuck on an import | [Fix import problems](#6-fix-import-problems) |

## Contents

1. [Import](#1-import)
2. [Run a file, or import it](#2-run-a-file-or-import-it)
3. [Lay out a project](#3-lay-out-a-project)
4. [Describe the project in `pyproject.toml`](#4-describe-the-project-in-pyprojecttoml)
5. [Add libraries](#5-add-libraries)
6. [Fix import problems](#6-fix-import-problems)
7. [Check before you finish](#7-check-before-you-finish)
8. [Practice](#8-practice)
9. [Explain it aloud](#9-explain-it-aloud)

---

## 1. Import

| Write | Then use | When |
|---|---|---|
| `import math` | `math.sqrt(16)` | The usual way: you see where the name comes from |
| `from math import sqrt` | `sqrt(16)` | You use one or two names often |
| `import numpy as np` | `np.array(…)` | A well-known short name |
| `from math import *` | `sqrt(16)` | Avoid it: nobody sees which names it brings |

**Module**: one `.py` file. **Package**: a folder of modules. **Library**: code that others wrote, usually one or more packages.

Python runs a module **once**, on the first import. After that, it uses the copy in `sys.modules`:

```python
import sys

import json
import json as again

print(json is again, "json" in sys.modules)
```

Output:

```text
True True
```

So keep the top level of a module cheap: define things there, and don't open files or connect to a database.

---

## 2. Run a file, or import it

`shop/prices.py`:

```python
"""Prices, with tax."""


def with_tax(price, rate=0.20):
    return round(price * (1 + rate), 2)


if __name__ == "__main__":          # only when you run this file itself
    print("test:", with_tax(10))
```

`shop/__init__.py` marks the folder as a package. It may be empty, or it can offer the main names:

```python
from shop.prices import with_tax

__all__ = ["with_tax"]
```

`shop/__main__.py` runs when someone starts the package:

```python
from shop import with_tax

print("total:", with_tax(50))
```

Start both from the folder **above** `shop`:

```bash
python -m shop
python -c "from shop import with_tax; print(with_tax(1))"
```

Output:

```text
total: 60.0
1.2
```

---

## 3. Lay out a project

```text
my-shop/
├── .gitignore            contains .venv/
├── README.md             what it does, and how to run it
├── pyproject.toml        name, Python version, libraries, tool settings
├── src/
│   └── shop/             your package
│       ├── __init__.py
│       ├── __main__.py   runs with python -m shop
│       ├── cli.py        holds main()
│       └── prices.py
└── tests/
    └── test_prices.py
```

**Why `src/`?** Tests then use the installed package, as your users do, and not the folder that happens to be there. For a small script, one folder without `src/` is fine.

One file until it gets hard to scroll. Then split by **subject** (`prices.py`, `orders.py`), not by kind (`classes.py`, `helpers.py`).

---

## 4. Describe the project in `pyproject.toml`

```toml
[project]
name = "my-shop"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = ["requests>=2.32,<3"]

[project.scripts]
my-shop = "shop.cli:main"          # makes the command my-shop

[dependency-groups]
dev = ["pytest", "ruff"]           # only for people who work on the code

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/shop"]            # needed here, because my-shop and shop differ
```

Install your own project so that changes to the code count at once:

```bash
python -m pip install -e .                 # with pip
python -m pip install --group dev          # needs pip 25.1 or later
uv sync                                    # with uv: .venv, project and dev group together
```

| Write | Means |
|---|---|
| `requests` | Any version |
| `requests==2.32.5` | Exactly this one |
| `requests>=2.32,<3` | 2.32 or later, but not 3 |
| `requests~=2.32` | The same as `>=2.32,<3` |

---

## 5. Add libraries

| Job | pip | uv |
|---|---|---|
| Add one | `python -m pip install requests` | `uv add requests` |
| Remove one | `python -m pip uninstall requests` | `uv remove requests` |
| See what is installed | `python -m pip list` | `uv pip list` |
| Fix the exact versions | `python -m pip freeze > requirements.txt` | `uv lock` writes `uv.lock` |
| Install the exact versions | `python -m pip install -r requirements.txt` | `uv sync --locked` |

**A library** gives wide ranges, so that it fits with others. **A program on a server** needs exact versions of everything. That list is a **lock file**. Save it in git.

Before you add a library, ask:

- Can the [standard library](python_stdlib_toolbox.md) do it?
- Did it have a release in the last year? Does its license fit?
- Is the name spelled right? Fake packages with almost the same name exist, and installing one can run its code.

**Watch out:** write `python -m pip`, not only `pip`. Then the library goes into the Python that runs your program.

---

## 6. Fix import problems

| You see | Usual cause | What to do |
|---|---|---|
| `No module named 'requests'` | Installed for another Python | Compare `python -c "import sys; print(sys.executable)"` with your `.venv` |
| `No module named 'shop'` | You are in the wrong folder, or it isn't installed | Run from the project folder, or `pip install -e .` |
| `attempted relative import with no known parent package` | You ran a file inside a package | `python -m shop.prices`, not `python shop/prices.py` |
| `module 'random' has no attribute 'randint'` | Your own file is called `random.py` | Rename it |
| `cannot import name … from partially initialized module` | Two files import each other | See below |

Which file did Python really import?

```python
import json
import sys
from pathlib import Path

print(Path(json.__file__).parent.name)       # the folder of the module
print(len(sys.path) > 1)                     # the folders where Python looks, in order
```

Output:

```text
json
True
```

### Two files that import each other

`orders.py` needs `customers.py`, and `customers.py` needs `orders.py`. When the second import runs, the first file isn't finished yet.

1. **Best:** move the shared part to a third file that both import.
2. Or `import orders`, and use `orders.total` later, inside a function.
3. Or put the import inside the function that needs it.
4. Needed only for a type hint? Put it under `if TYPE_CHECKING:`.

---

## 7. Check before you finish

- Does it run on a fresh copy, with a new `.venv` and only the steps in the README?
- Is `.venv/` in `.gitignore`?
- Does importing a module print, connect or change anything? It shouldn't.
- Is every import used, and is every imported library listed?
- Are passwords and keys kept out of the code? Read them from [environment variables](python_stdlib_toolbox.md#8-options-settings-and-other-programs).

---

## 8. Practice

1. Write `dice.py` with `roll(times)`, and use it from `game.py`. Running `dice.py` itself prints one test roll.
2. You have `tools/report.py`, and it says `from .prices import with_tax`. `python tools/report.py` fails. Why, and what do you type instead?
3. A colleague gets `ModuleNotFoundError`, but you don't. Name two likely causes.

<details>
<summary>Answers</summary>

1. See [the solution in Python 101](https://paramraghavan.github.io/sparksql-awsglue/python-101.html#py-modules).
2. The dot means "this package", but Python started the file alone, so there is no package. Run `python -m tools.report` from the folder above `tools`.
3. The library is missing from `pyproject.toml` or `requirements.txt`. Or their editor uses a different Python, not the one in `.venv`.

</details>

**Small project:** take one of your programs that has more than 100 lines. Split it into a package with `__main__.py`, add a `pyproject.toml`, and run it with `python -m`.

---

## 9. Explain it aloud

<details>
<summary>What does <code>if __name__ == "__main__":</code> do?</summary>

The code below it runs only when you start the file itself, not when another file imports it. Python sets `__name__` to `"__main__"` in the file you start.

</details>

<details>
<summary>What happens when you import the same module twice?</summary>

Python runs it only the first time, and keeps it in `sys.modules`. The second import returns the same object.

</details>

<details>
<summary>What is the difference between <code>pyproject.toml</code> and a lock file?</summary>

`pyproject.toml` says what the project needs, usually as ranges. The lock file lists the exact version of every library, including the ones your libraries need, so that every computer gets the same.

</details>

---

Docs: [modules](https://docs.python.org/3/tutorial/modules.html) · [packaging guide](https://packaging.python.org/) · [pyproject.toml](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/) · [uv](https://docs.astral.sh/uv/)

Next: [Comprehensions and generators](python_iterators_generators.md) · Back to [Start here](START_HERE.md)
