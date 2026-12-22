# Standard Library Toolbox: What Comes with Python

Look here before you install a library or write it yourself. Each tool has a small, working example.
**Requires Python 3.11 or later.** Every example runs on its own.

New to Python? See [Everyday tools in Python 101](https://paramraghavan.github.io/sparksql-awsglue/python-101.html#py-tools) for dates, patterns, logs and options, step by step.

## Contents

1. [Find a tool by task](#1-find-a-tool-by-task)
2. [Sorted data](#2-sorted-data)
3. [Dates and time zones](#3-dates-and-time-zones)
4. [Text helpers](#4-text-helpers)
5. [Numbers and random values](#5-numbers-and-random-values)
6. [Files and folders](#6-files-and-folders)
7. [Logs](#7-logs)
8. [Options, settings and other programs](#8-options-settings-and-other-programs)
9. [A small database](#9-a-small-database)
10. [The web](#10-the-web)
11. [Names for fixed choices](#11-names-for-fixed-choices)
12. [Tools you start from the terminal](#12-tools-you-start-from-the-terminal)
13. [Practice](#13-practice)

---

## 1. Find a tool by task

| I want to | Use | More |
|---|---|---|
| Count, group, or use both ends | `collections` | [Collections](python_collections.md#8-ready-made-helpers) |
| Combine or cut up loops | `itertools` | [Generators](python_iterators_generators.md#5-itertools-ready-made-loops) |
| Remember results | `functools.cache` | [Decorators](python_decorators_context_managers.md#5-remember-results-with-cache) |
| Keep a sorted list, or always take the smallest | `bisect`, `heapq` | [2](#2-sorted-data) |
| Work with dates and time zones | `datetime`, `zoneinfo` | [3](#3-dates-and-time-zones) |
| Find text by a pattern | `re` | [Strings and regex](python_strings_regex_dates.md#3-regular-expressions) |
| Wrap, compare or fill in text | `textwrap`, `difflib`, `string` | [4](#4-text-helpers) |
| Average, median, spread | `statistics` | [5](#5-numbers-and-random-values) |
| Pick at random | `random`; for passwords `secrets` | [5](#5-numbers-and-random-values) |
| Find, copy or pack files | `pathlib`, `shutil`, `tempfile`, `zipfile` | [6](#6-files-and-folders) |
| Read CSV, JSON or TOML | `csv`, `json`, `tomllib` | [Files and data](python_files_data.md) |
| Keep a log | `logging` | [7](#7-logs) |
| Read command-line options | `argparse` | [8](#8-options-settings-and-other-programs) |
| Start another program | `subprocess` | [8](#8-options-settings-and-other-programs) |
| Store data in a small database | `sqlite3` | [9](#9-a-small-database) |
| Work with web addresses | `urllib.parse` | [10](#10-the-web) |
| Fixed choices with names | `enum` | [11](#11-names-for-fixed-choices) |
| Run things at the same time | `concurrent.futures`, `asyncio` | [Concurrency](python_concurrency.md) |
| Measure speed | `timeit`, `cProfile` | [Performance](python_performance.md) |
| Test | `unittest`; most teams install `pytest` | [Testing](python_testing.md) |

---

## 2. Sorted data

```python
import bisect
import heapq

scores = [10, 20, 30]
bisect.insort(scores, 25)                       # insert, and stay sorted
print(scores, bisect.bisect_left(scores, 20))   # find a position fast

limits = [60, 70, 80, 90]
print(["FDCBA"[bisect.bisect_right(limits, s)] for s in (59, 60, 85, 100)])

jobs = [(2, "clean"), (1, "backup"), (3, "report")]
heapq.heapify(jobs)
heapq.heappush(jobs, (0, "alarm"))
print(heapq.heappop(jobs), heapq.heappop(jobs))
print(heapq.nlargest(2, [4, 9, 1, 7]))
```

Output:

```text
[10, 20, 25, 30] 1
['F', 'D', 'B', 'A']
(0, 'alarm') (1, 'backup')
[9, 7]
```

---

## 3. Dates and time zones

```python
from datetime import UTC, date, datetime, timedelta
from zoneinfo import ZoneInfo

start = date(2026, 1, 31)
print(start + timedelta(days=30), (date(2026, 7, 1) - start).days)
print(f"{start:%d %B %Y}", datetime.strptime("18/07/2026", "%d/%m/%Y").date())

call = datetime(2026, 7, 1, 9, 0, tzinfo=ZoneInfo("America/New_York"))
print(call.astimezone(ZoneInfo("Asia/Kolkata")))
print(call.astimezone(UTC).isoformat())

print(datetime.fromisoformat("2026-07-01T13:00:00Z") == call)     # the same moment
```

Output:

```text
2026-03-02 151
31 January 2026 2026-07-18
2026-07-01 18:30:00+05:30
2026-07-01T13:00:00+00:00
True
```

- **Store UTC**, and convert only to show it. For "now", write `datetime.now(UTC)`.
- Don't use `datetime.utcnow()`. It returns a time without a zone, and Python 3.12 and later warn about it.
- Use `zoneinfo`, not the older `pytz`. On Windows, also install `tzdata`.
- To measure how long something takes, use `time.perf_counter()`. The clock on the wall can jump.

More: [dates in depth](python_strings_regex_dates.md#4-dates)

---

## 4. Text helpers

```python
import difflib
import textwrap
from string import Template

text = "Python comes with many tools, so look here first."
print(textwrap.fill(text, width=28))
print(textwrap.shorten(text, width=24, placeholder="..."))

message = """\
    Hello,
      see you soon."""
print(textwrap.dedent(message))

print(difflib.get_close_matches("appel", ["apple", "pear", "grape"], n=1))
print(Template("Hi $name").substitute(name="Mia"))     # safe for text that users write
```

Output:

```text
Python comes with many
tools, so look here first.
Python comes with...
Hello,
  see you soon.
['apple']
Hi Mia
```

---

## 5. Numbers and random values

```python
import math
import random
import secrets
import statistics

data = [2, 3, 3, 10]
print(statistics.mean(data), statistics.median(data), statistics.mode(data))
print(round(statistics.stdev(data), 2))
print(math.gcd(12, 18), math.lcm(4, 6), math.comb(5, 2), math.isqrt(17), math.ceil(2.1))

rng = random.Random(7)                       # its own generator: the same values on each run
print(rng.randint(1, 6) in range(1, 7), len(rng.sample(range(100), k=3)))

print(len(secrets.token_urlsafe(16)) >= 16)  # for passwords and links
```

Output:

```text
4.5 3.0 3
3.7
6 12 10 4 3
True 3
True
```

**Watch out:** `random` can be predicted. For anything secret, use `secrets`.

---

## 6. Files and folders

```python
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as folder:            # deletes itself at the end
    folder = Path(folder)
    source = folder / "photos"
    source.mkdir()
    (source / "a.txt").write_text("one", encoding="utf-8")
    (source / "b.txt").write_text("two!", encoding="utf-8")

    shutil.copytree(source, folder / "backup")
    archive = shutil.make_archive(str(folder / "photos"), "zip", source)

    print(sorted(p.name for p in folder.iterdir()))
    print(sum(p.stat().st_size for p in source.rglob("*") if p.is_file()), "bytes")
    print(Path(archive).suffix)
print(folder.exists())
```

Output:

```text
['backup', 'photos', 'photos.zip']
7 bytes
.zip
False
```

**Watch out:** `shutil.rmtree(folder)` and `path.unlink()` delete at once. Nothing goes to the trash.

---

## 7. Logs

```python
import logging
import sys

logging.basicConfig(level=logging.INFO, stream=sys.stdout,
                    format="%(levelname)s %(name)s: %(message)s")
log = logging.getLogger("shop.orders")          # in your code: getLogger(__name__)

log.debug("hidden, because DEBUG is below INFO")
log.info("loaded %d orders", 12)                # commas, not an f-string
try:
    1 / 0
except ZeroDivisionError as error:
    log.warning("skipped row 7: %s", error)     # log.exception(...) also adds the traceback
```

Output:

```text
INFO shop.orders: loaded 12 orders
WARNING shop.orders: skipped row 7: division by zero
```

| Level | Use it for |
|---|---|
| `DEBUG` | Details for finding a problem |
| `INFO` | Normal steps |
| `WARNING` | Odd, but the program goes on |
| `ERROR` | Something failed |
| `CRITICAL` | The program can't go on |

Set up logging once, where the program starts. A **library** only calls `getLogger`. Never log passwords or personal data.

---

## 8. Options, settings and other programs

```python
import argparse

parser = argparse.ArgumentParser(description="Greet someone.")
parser.add_argument("name")
parser.add_argument("--times", type=int, default=1)
parser.add_argument("--style", choices=["plain", "loud"], default="plain")
parser.add_argument("--dry-run", action="store_true")

args = parser.parse_args(["Mia", "--times", "2"])       # normally: parse_args()
print(args.name, args.times, args.style, args.dry_run)
```

Output:

```text
Mia 2 plain False
```

```python
import os
import subprocess
import sys

print(os.environ.get("SHOP_MODE", "test"))       # settings and secrets from outside the code

result = subprocess.run(
    [sys.executable, "-c", "print(6 * 7)"],      # a list: the program, then its arguments
    capture_output=True, text=True, check=True, timeout=30,
)
print(result.stdout.strip())
```

Output:

```text
test
42
```

| Setting | Why |
|---|---|
| A list, and no `shell=True` | Nobody can add a second command |
| `check=True` | A failed program raises an error |
| `timeout=30` | It can't hang forever |

---

## 9. A small database

```python
import sqlite3
from contextlib import closing

with closing(sqlite3.connect(":memory:")) as db:      # or a file: "shop.db"
    db.row_factory = sqlite3.Row                      # read columns by name
    db.execute("CREATE TABLE items (name TEXT PRIMARY KEY, cents INTEGER)")

    with db:                                          # save all, or undo all on an error
        db.executemany("INSERT INTO items VALUES (?, ?)", [("tea", 400), ("cake", 600)])

    wanted = "tea"
    row = db.execute("SELECT * FROM items WHERE name = ?", (wanted,)).fetchone()
    print(row["name"], row["cents"])
```

Output:

```text
tea 400
```

**Watch out:** always pass values with `?`. SQL made with an f-string lets a stranger change your data (**SQL injection**). And `with db:` saves, but doesn't close.

---

## 10. The web

```python
from urllib.parse import parse_qs, urlencode, urljoin, urlsplit

url = "https://example.com/search?q=green+tea&page=2"
parts = urlsplit(url)
print(parts.hostname, parts.path, parse_qs(parts.query))
print(urlencode({"q": "tea & cake", "page": 1}))
print(urljoin("https://example.com/shop/", "tea.html"))
```

Output:

```text
example.com /search {'q': ['green tea'], 'page': ['2']}
q=tea+%26+cake&page=1
https://example.com/shop/tea.html
```

To fetch a page, most people install `requests` or `httpx`. Always set a `timeout`. To try a folder of web pages on your own computer, run `python -m http.server`.

---

## 11. Names for fixed choices

```python
from enum import StrEnum, auto


class Status(StrEnum):
    OPEN = auto()
    PAID = auto()


order = {"id": 7, "status": "paid"}
status = Status(order["status"])                # text to enum: a wrong value raises an error
print(status is Status.PAID, status == "paid", list(Status))

try:
    Status("piad")
except ValueError as error:
    print(error)
```

Output:

```text
True True [<Status.OPEN: 'open'>, <Status.PAID: 'paid'>]
'piad' is not a valid Status
```

An `Enum` catches typos that plain text hides.

---

## 12. Tools you start from the terminal

| Command | Does |
|---|---|
| `python -m http.server` | Shares the current folder as a website, on your computer |
| `python -m json.tool data.json` | Prints JSON neatly |
| `python -m venv .venv` | Makes an environment |
| `python -m timeit "sum(range(100))"` | Measures a line of code |
| `python -m cProfile -s cumtime app.py` | Shows where the time goes |
| `python -m pdb app.py` | Starts the debugger |
| `python -m zipfile -l photos.zip` | Lists what is in a zip file |
| `python -m calendar 2026 7` | Prints a month |

**Watch out:** `http.server` is only for trying things out. By default, others on your network can open it too. Add `--bind 127.0.0.1` to keep it private.

---

## 13. Practice

1. How many days are there from 15 March 2026 to 1 January 2027? On which weekday does that January start?
2. A meeting is at 16:00 in Berlin on 10 December 2026. What time is it in Tokyo?
3. Print the three words in `"to be or not to be that is the question"` that appear most often.
4. Write a program that takes a folder and an ending, such as `.jpg`, and prints the number of files and their total size.

<details>
<summary>Answers</summary>

```python
import argparse
from collections import Counter
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

new_year = date(2027, 1, 1)
print((new_year - date(2026, 3, 15)).days, f"{new_year:%A}")

meeting = datetime(2026, 12, 10, 16, 0, tzinfo=ZoneInfo("Europe/Berlin"))
print(f"{meeting.astimezone(ZoneInfo('Asia/Tokyo')):%d %b %H:%M}")

print(Counter("to be or not to be that is the question".split()).most_common(3))


def main(arguments=None):
    parser = argparse.ArgumentParser(description="Count files.")
    parser.add_argument("folder", type=Path)
    parser.add_argument("ending")
    args = parser.parse_args(arguments)
    files = [p for p in args.folder.rglob(f"*{args.ending}") if p.is_file()]
    print(len(files), "files,", sum(p.stat().st_size for p in files), "bytes")


Path("a.txt").write_text("hello", encoding="utf-8")
main([".", ".txt"])
```

Output:

```text
292 Friday
11 Dec 00:00
[('to', 2), ('be', 2), ('or', 1)]
1 files, 5 bytes
```

</details>

---

More: [patterns in the standard library](python_stdlib_patterns.md) shows how several of these tools work inside.

Docs: [the standard library](https://docs.python.org/3/library/)

Next: [Testing](python_testing.md) · Back to [Start here](START_HERE.md)
