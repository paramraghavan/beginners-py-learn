# Files and Data in Python: Text, CSV, JSON, TOML and YAML

How to read and write data without losing any, and without surprises on another computer.
**Requires Python 3.11 or later.** Every example runs on its own, and makes the files it needs.

| You are | Read |
|---|---|
| New to Python | [Python 101, topic 8](https://paramraghavan.github.io/sparksql-awsglue/python-101.html#py-files) first, then sections 1 to 5 here |
| Looking something up | [Which format?](#1-which-format) and [Jump to a task](#2-jump-to-a-task) |
| Preparing for an interview | Sections [6](#6-large-files), [7](#7-write-safely) and [10](#10-explain-it-aloud) |

## Contents

1. [Which format?](#1-which-format)
2. [Jump to a task](#2-jump-to-a-task)
3. [Text files](#3-text-files)
4. [CSV](#4-csv)
5. [JSON, TOML and YAML](#5-json-toml-and-yaml)
6. [Large files](#6-large-files)
7. [Write safely](#7-write-safely)
8. [Check before you finish](#8-check-before-you-finish)
9. [Practice](#9-practice)
10. [Explain it aloud](#10-explain-it-aloud)

---

## 1. Which format?

| Format | Good for | In Python |
|---|---|---|
| Text | Notes, logs | `open()`, `Path.read_text()` |
| CSV | One table, for a spreadsheet | `csv`, or pandas |
| JSON | Nested data, web services | `json` |
| JSON Lines | Logs, and many records | `json`, one line at a time |
| TOML | Settings that people edit | `tomllib` (reads only) |
| YAML | Settings for other tools | `yaml.safe_load` (install `pyyaml`) |
| SQLite | Data that you search and change | [`sqlite3`](python_stdlib_toolbox.md#9-a-small-database) |
| Parquet | Large tables | pandas with `pyarrow` |

---

## 2. Jump to a task

| I want to | Write |
|---|---|
| Read a small file | `Path("a.txt").read_text(encoding="utf-8")` |
| Read line by line | `for line in file:` |
| Add to the end | `open(path, "a", encoding="utf-8")` |
| Never overwrite | `open(path, "x", encoding="utf-8")` |
| Find files | `Path("photos").rglob("*.jpg")` |
| Make a folder | `path.mkdir(parents=True, exist_ok=True)` |
| Find a file next to my program | `Path(__file__).parent / "data.csv"` |
| Copy, or move across disks | `shutil.copy2(a, b)`, `shutil.move(a, b)` |
| Use a folder that deletes itself | `with TemporaryDirectory() as folder:` |

---

## 3. Text files

```python
from pathlib import Path

with open("notes.txt", "w", encoding="utf-8") as file:     # w erases the file first
    file.write("Buy milk\n")
    file.write("Call Zoë\n")

with open("notes.txt", encoding="utf-8") as file:
    for number, line in enumerate(file, start=1):
        print(number, line.rstrip("\n"))

path = Path("photos") / "2026" / "beach.jpg"
print(path.name, path.stem, path.suffix, path.parent.name)
print(path.exists(), Path("notes.txt").stat().st_size, "bytes")
```

Output:

```text
1 Buy milk
2 Call Zoë
beach.jpg beach .jpg 2026
False 19 bytes
```

`with` closes the file, even after an error.

**Watch out:**

- **Always write `encoding="utf-8"`.** Before Python 3.15, the default depended on the computer.
- `"w"` erases the file at once, before you write anything.
- Python looks in the folder where you **started** the program. Not found? Print `Path.cwd()`.

### Strange letters

```python
data = "café".encode("utf-8")
print(data.decode("latin-1"))                 # the wrong encoding: no error, wrong letters

excel_file = b"\xef\xbb\xbfname,age\n"        # Excel adds an invisible mark
print(repr(excel_file.decode("utf-8")))
print(repr(excel_file.decode("utf-8-sig")))   # removes it
```

Output:

```text
cafÃ©
'\ufeffname,age\n'
'name,age\n'
```

---

## 4. CSV

```python
import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path

Path("orders.csv").write_text(
    'item,price\n"tea, green",4.00\ncake,free\nsoup\njuice,3.50\n', encoding="utf-8")

good, bad = [], []
with open("orders.csv", encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)
    for row in reader:
        try:
            row["price"] = Decimal(row["price"])         # every value is text at first
        except (InvalidOperation, TypeError):            # TypeError: no price at all
            bad.append((reader.line_num, row["item"]))
        else:
            good.append(row)

print(sum(row["price"] for row in good))
print("skipped:", bad)

with open("clean.csv", "w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=["item", "price"])
    writer.writeheader()
    writer.writerows(good)
print(Path("clean.csv").read_text(encoding="utf-8"))
```

Output:

```text
7.50
skipped: [(3, 'cake'), (4, 'soup')]
item,price
"tea, green",4.00
juice,3.50
```

**Watch out:**

- Don't use `line.split(",")`. It cuts `"tea, green"` in two.
- Write `newline=""`. Without it, you get empty lines on Windows.
- If people open your file in Excel, a value that starts with `=` runs as a formula. Check values that come from strangers.

---

## 5. JSON, TOML and YAML

```python
import json
from datetime import date
from decimal import Decimal


def to_json(value):
    """Say how to write the types that JSON doesn't have."""
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, set):
        return sorted(value)
    raise TypeError(f"can't write {type(value).__name__}")


order = {"day": date(2026, 7, 1), "price": Decimal("4.10"), "tags": {"new", "hot"}, 7: ("a", None)}
text = json.dumps(order, default=to_json, indent=2, ensure_ascii=False)
print(text)

back = json.loads(text)
print(back["7"], type(back["day"]).__name__)      # the tuple is now a list, the key is text
print(json.loads('{"price": 4.10}', parse_float=Decimal))
```

Output:

```text
{
  "day": "2026-07-01",
  "price": "4.10",
  "tags": [
    "hot",
    "new"
  ],
  "7": [
    "a",
    null
  ]
}
['a', None] str
{'price': Decimal('4.10')}
```

| | Text in your program | A file |
|---|---|---|
| Python → JSON | `json.dumps(data)` | `json.dump(data, file)` |
| JSON → Python | `json.loads(text)` | `json.load(file)` |

**Settings in TOML:**

```python
import tomllib

settings = tomllib.loads("""
title = "My shop"
[report]
top = 3
day = 2026-07-01
""")
print(settings["report"]["top"] + 1, settings["report"]["day"].year)     # real types
```

Output:

```text
4 2026
```

**Settings in YAML:** always use `safe_load`. Other loaders can run code that is hidden in the file.

```python
import yaml        # python -m pip install pyyaml

settings = yaml.safe_load("""
country: NO
version: 1.10
code: "007"
""")
print(settings)
```

Output:

```text
{'country': False, 'version': 1.1, 'code': '007'}
```

**Watch out:** YAML guesses types. Here `NO` became `False`, and `1.10` became `1.1`. Put quotes around text.

---

## 6. Large files

Go through the file line by line. Only one line is in memory at a time:

```python
import json
from collections import Counter

with open("events.jsonl", "w", encoding="utf-8") as file:         # JSON Lines: one object per line
    for number in range(1000):
        file.write(json.dumps({"id": number, "ok": number % 10 != 0}) + "\n")


def read_events(path):
    with open(path, encoding="utf-8") as file:
        for line in file:
            yield json.loads(line)


print(Counter(event["ok"] for event in read_events("events.jsonl")))
```

Output:

```text
Counter({True: 900, False: 100})
```

For a large file that isn't text, read pieces:

```python
import hashlib
from pathlib import Path

Path("big.bin").write_bytes(b"x" * 1_000_000)

checksum = hashlib.sha256()
with open("big.bin", "rb") as file:
    while piece := file.read(65_536):         # := stores the value and tests it
        checksum.update(piece)
print(checksum.hexdigest()[:16])
```

Output:

```text
1b977e9f84f1b26b
```

Need only a checksum of one file? `hashlib.file_digest(file, "sha256")` does the loop for you.

---

## 7. Write safely

If the program stops halfway, a normal write leaves a broken file. Write to a second file, then swap:

```python
import json
import os
from pathlib import Path


def save_json(data, path):
    path = Path(path)
    temporary = path.with_name(path.name + ".tmp")
    with open(temporary, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)
        file.flush()
        os.fsync(file.fileno())           # really on the disk
    os.replace(temporary, path)           # swaps in one step


save_json({"level": 4}, "game.json")
print(Path("game.json").read_text(encoding="utf-8"))
print(sorted(p.name for p in Path(".").glob("game*")))
```

Output:

```text
{
  "level": 4
}
['game.json']
```

Readers see the old file or the new one, never half of it. Both files must be on the same disk.

### File names from other people

`../../secret.txt` leaves your folder. Check before you open:

```python
from pathlib import Path


def safe_path(folder, name):
    folder = Path(folder).resolve()
    path = (folder / name).resolve()
    if not path.is_relative_to(folder):
        raise ValueError(f"outside the folder: {name}")
    return path


print(safe_path("uploads", "cat.jpg").name)
try:
    safe_path("uploads", "../../secret.txt")
except ValueError as error:
    print(error)
```

Output:

```text
cat.jpg
outside the folder: ../../secret.txt
```

**Watch out:** never open a `pickle` file from someone else. It can run any code on your computer. Use JSON.

---

## 8. Check before you finish

- Does every `open()` have `encoding=`, and is it inside a `with`?
- Are bad rows counted and reported, not dropped silently?
- Did money stay `Decimal` or text all the way?
- What happens with an empty file, a missing file and a missing column?
- Would it still work with a file 100 times as large?

---

## 9. Practice

1. Count the lines, words and characters in a text file.
2. Turn a CSV file into JSON Lines, with the prices as numbers.
3. Find the three largest files in a folder and the folders inside it.

<details>
<summary>Answers</summary>

```python
import csv
import json
from pathlib import Path

Path("poem.txt").write_text("One small step\nand then one more\n", encoding="utf-8")
text = Path("poem.txt").read_text(encoding="utf-8")
print(len(text.splitlines()), len(text.split()), len(text))

Path("in.csv").write_text("item,price\ntea,4\ncake,6.5\n", encoding="utf-8")
with open("in.csv", encoding="utf-8", newline="") as source, \
        open("out.jsonl", "w", encoding="utf-8") as target:
    for row in csv.DictReader(source):
        row["price"] = float(row["price"])
        target.write(json.dumps(row) + "\n")
print(Path("out.jsonl").read_text(encoding="utf-8"))

files = [p for p in Path(".").rglob("*.*") if p.is_file() and p.suffix != ".py"]
for path in sorted(files, key=lambda p: p.stat().st_size, reverse=True)[:3]:
    print(path, path.stat().st_size)
```

Output:

```text
2 7 33
{"item": "tea", "price": 4.0}
{"item": "cake", "price": 6.5}

out.jsonl 61
poem.txt 33
in.csv 26
```

</details>

**Small project:** write a report that reads a CSV file of purchases, adds them up by category, reports the bad rows, and saves the result as JSON. Then compare it with [report.py in Python 101](https://paramraghavan.github.io/sparksql-awsglue/python-101.html#py-tests). For a larger example with logging and tests, copy the [starter project](projects/starter-project/README.md).

---

## 10. Explain it aloud

<details>
<summary>How do you process a file that is larger than your memory?</summary>

Loop over the file, so that only one line is in memory, and pass the results on with a generator. Avoid `read()` and `readlines()`.

</details>

<details>
<summary>How do you make sure a crash doesn't leave half a file?</summary>

Write to a temporary file in the same folder, call `os.fsync`, then `os.replace` it. The swap happens in one step.

</details>

<details>
<summary>What can change when you save data as JSON and load it again?</summary>

Tuples become lists, and number keys become text. Dates, sets and `Decimal` give an error unless you say how to write them.

</details>

<details>
<summary>Why <code>yaml.safe_load</code>, and not <code>yaml.load</code>?</summary>

`safe_load` creates only simple values. Unsafe loaders can create any Python object, so a harmful file can run code.

</details>

---

Docs: [pathlib](https://docs.python.org/3/library/pathlib.html) · [csv](https://docs.python.org/3/library/csv.html) · [json](https://docs.python.org/3/library/json.html) · [tomllib](https://docs.python.org/3/library/tomllib.html)

Next: [Modules and packages](python_modules_packages.md) · Back to [Start here](START_HERE.md)
