# Strings, Regular Expressions and Dates in Python

How to clean, check, search and convert text. Useful for a first project, everyday work and coding interviews.
**Requires Python 3.10 or later.** Every example runs on its own.

New to strings? Read [section 2.3 of the study guide](python-study-guide.md#23-strings-in-depth) first.

## Contents

1. [Which tool should I use?](#1-which-tool-should-i-use)
2. [String methods to know](#2-string-methods-to-know)
3. [Regular expressions](#3-regular-expressions)
4. [Dates](#4-dates)
5. [Worked example: clean up mixed dates](#5-worked-example-clean-up-mixed-dates)
6. [Common text tasks](#6-common-text-tasks)
7. [Check before you finish](#7-check-before-you-finish)
8. [Practice](#8-practice)

---

## 1. Which tool should I use?

| You want to | Use |
|---|---|
| Find, replace or split **fixed** text | String methods: `in`, `replace()`, `split()` |
| Find text that follows a **pattern**, such as "4 digits" | Regular expressions: `re` |
| Check or change a **date** | `datetime` |
| Read JSON, CSV, HTML or a web address | A ready-made tool: `json`, `csv`, an HTML parser, `urllib.parse` |

Start with string methods. They are easier to read than a regular expression.

---

## 2. String methods to know

```python
text = "  Hello, World  "

print(repr(text.strip()))                 # remove spaces at both ends
print("a,b,,c".split(","))                # keeps the empty part
print("a  b".split())                     # no argument: splits on any spaces, drops empty parts
print("-".join(["2026", "11", "26"]))
print("report.csv".endswith((".csv", ".json")))   # a tuple means "any of these"
print("banana".find("na"), "banana".find("x"))    # position, or -1 if missing
print("banana".count("a"))
print("banana".replace("a", "o", 1))      # replace only the first one
print("7".zfill(3), f"{7:03d}")           # add leading zeros
print(f"{3.14159:.2f}", f"{1234567:,}")
print("abc"[::-1])                        # reverse
```

Output:

```text
'Hello, World'
['a', 'b', '', 'c']
['a', 'b']
2026-11-26
True
2 -1
3
bonana
007 007
3.14 1,234,567
cba
```

**Watch out:**

- **Strings never change.** `text.strip()` returns a new string, so store the result: `text = text.strip()`.
- **Joining many pieces:** collect them in a list and use `"".join(parts)`. Using `+=` in a long loop can be slow, because Python may copy the text each time.
- **`strip("abc")` removes characters, not a word.** To remove a word at the start or end, use `removeprefix()` or `removesuffix()`.

---

## 3. Regular expressions

A regular expression (regex) describes the **shape** of text. For example, `\d{4}` means "four digits".

### Pattern symbols

| Pattern | Matches |
|---|---|
| `\d` `\w` `\s` | A digit; a letter, digit or underscore; a space, tab or new line |
| `\D` `\W` `\S` | The opposite of each |
| `.` | Any character except a new line |
| `[abc]` `[a-z]` `[^0-9]` | One of these; a range; anything except these |
| `*` `+` `?` | 0 or more; 1 or more; 0 or 1 |
| `{4}` `{2,4}` `{2,}` | Exactly 4; 2 to 4; at least 2 |
| `*?` `+?` | As **few** as possible |
| `^` `$` | Start; end |
| `\b` | Edge of a word |
| `(...)` | A group you can read afterwards |
| `(?:...)` | A group you don't need to read |
| `(?P<year>...)` | A group with a name |
| `cat\|dog` | Either one |
| `(?=...)` `(?!...)` | Followed by; not followed by |

In code, write "either one" as `cat|dog`. Always put `r` before the pattern, as in `r"\d+"`, so that Python leaves the backslashes alone.

### Which function?

| Question | Function |
|---|---|
| Is the **whole** text valid? | `re.fullmatch` |
| Is it **somewhere** in the text? | `re.search` |
| What are **all** the matches? | `re.findall`, or `re.finditer` for match objects |
| Can I **replace** it? | `re.sub` |

```python
import re

# match checks only the start, so it accepts extra text at the end
print(bool(re.match(r"\d{4}-\d{2}", "2026-11xyz")))
print(bool(re.fullmatch(r"\d{4}-\d{2}", "2026-11xyz")))

# $ also matches before a final new line; fullmatch doesn't
print(bool(re.match(r"^\d+$", "123\n")), bool(re.fullmatch(r"\d+", "123\n")))

# named groups
m = re.fullmatch(r"(?P<year>\d{4})-(?P<month>\d{2})", "2026-11")
print(m["year"], m["month"], m.groupdict())

# as much as possible, then as little as possible
print(re.findall(r"<.+>", "<b>hi</b>"), re.findall(r"<.+?>", "<b>hi</b>"))

# replace, using the groups or a function
print(re.sub(r"(\w+), (\w+)", r"\2 \1", "Silva, Ana"))
print(re.sub(r"\d+", lambda m: str(int(m.group()) * 2), "a1 b20"))
```

Output:

```text
True
False
True False
2026 11 {'year': '2026', 'month': '11'}
['<b>hi</b>'] ['<b>', '</b>']
Ana Silva
a2 b40
```

**Watch out:**

- **To check input, use `fullmatch`, not `match`.** This is the most common regex mistake.
- **No match gives `None`.** Test it with `if m:` before reading a group.
- **`\d` also matches digits from other alphabets.** Use `[0-9]` to accept only 0 to 9.
- **With groups, `findall` returns the groups**, not the whole match. Use `(?:...)` or `finditer` if you want the whole match.

---

## 4. Dates

```python
from datetime import date, datetime, timedelta

print(datetime.strptime("19/12/2016", "%d/%m/%Y"))         # text -> date (p = parse)
print(datetime(2016, 12, 19).strftime("%Y%m%d"))           # date -> text (f = format)
print(date.fromisoformat("2026-11-26"))                    # shortest way for YYYY-MM-DD

print(date(2026, 11, 26) + timedelta(days=7))
print((date(2026, 12, 25) - date(2026, 11, 26)).days, "days")
print(date(2026, 11, 26).weekday())                        # Monday is 0
```

Output:

```text
2016-12-19 00:00:00
20161219
2026-11-26
2026-12-03
29 days
3
```

| Code | Meaning | Example |
|---|---|---|
| `%Y` / `%y` | Year, 4 or 2 digits | 2026 / 26 |
| `%m` / `%d` | Month / day | 11 / 26 |
| `%B` / `%b` | Month name, full or short | November / Nov |
| `%A` / `%a` | Day name, full or short | Thursday / Thu |
| `%H:%M:%S` | 24-hour time | 14:05:00 |
| `%I %p` | 12-hour time | 02 PM |
| `%j` | Day of the year | 330 |

`%m` is the **month** and `%M` is the **minute**. Mixing them up is a common mistake.

**Two things `strptime` does:**

- **It rejects dates that don't exist.** `30 February` raises `ValueError`.
- **It accepts one digit where you may expect two.** `strptime("2026/2/5", "%Y/%m/%d")` works. If the shape must be exact, check it with `fullmatch` first.

**Time zones:** use the built-in `zoneinfo`, not `pytz`. On Windows, also run `python -m pip install tzdata`.

```python
from datetime import datetime
from zoneinfo import ZoneInfo

meeting = datetime(2026, 7, 1, 9, 0, tzinfo=ZoneInfo("America/New_York"))
print(meeting.astimezone(ZoneInfo("Asia/Kolkata")))
```

Output:

```text
2026-07-01 18:30:00+05:30
```

---

## 5. Worked example: clean up mixed dates

**Task:** a club's sign-up sheet has dates written in different ways. Turn each into `YYYY-MM-DD`. Report the ones that aren't valid.

**Accepted:** `2026-11-26`, `26.11.2026` and `26 Nov 2026`.

Each rule has a pattern for the **shape** and a format for the **date**. You need both: the pattern rejects `5.1.2026`, and `strptime` rejects `30.02.2026`.

```python
import re
from datetime import datetime

RULES = [
    (re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}"), "%Y-%m-%d"),
    (re.compile(r"[0-9]{2}\.[0-9]{2}\.[0-9]{4}"), "%d.%m.%Y"),
    (re.compile(r"[0-9]{2} [A-Z][a-z]{2} [0-9]{4}"), "%d %b %Y"),
]


def clean_date(text: str) -> str | None:
    """Return the date as YYYY-MM-DD, or None if it isn't valid."""
    for shape, date_format in RULES:
        if shape.fullmatch(text):
            try:
                return datetime.strptime(text, date_format).strftime("%Y-%m-%d")
            except ValueError:            # right shape, but no such date
                return None
    return None


good, bad = [], []
for text in ["2026-11-26", "26.11.2026", "05 Jan 2026", "5.1.2026", "30.02.2026", "tomorrow"]:
    cleaned = clean_date(text)
    if cleaned:
        good.append(cleaned)
    else:
        bad.append(text)

print(good)
print("Please check:", bad)
```

Output:

```text
['2026-11-26', '2026-11-26', '2026-01-05']
Please check: ['5.1.2026', '30.02.2026', 'tomorrow']
```

**Why it works well:** a new format is one more line in `RULES`, and bad values are reported instead of lost.

**Watch out:** `01/02/2026` could mean 1 February or January 2. No code can tell which. Ask, or find out where the data comes from. Month names such as `Nov` depend on the computer's language settings.

---

## 6. Common text tasks

### Hide a card number

```python
import re


def hide_card(text: str) -> str:
    """Show only the last 4 digits of a 16-digit number."""
    return re.sub(r"\b(?:[0-9]{4}[ -]?){3}([0-9]{4})\b", r"**** **** **** \1", text)


print(hide_card("Paid with 4111-1111-1111-1111 today"))
print(hide_card("Order 123456"))
```

Output:

```text
Paid with **** **** **** 1111 today
Order 123456
```

### Find email addresses, without repeats

```python
import re


def find_emails(text: str) -> list[str]:
    found = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    return list(dict.fromkeys(email.lower() for email in found))   # drops repeats, keeps the order


print(find_emails("Ana@example.com, raj@example.org; ana@example.com and bad@address"))
```

Output:

```text
['ana@example.com', 'raj@example.org']
```

This finds typical addresses. It doesn't prove that an address exists.

### Turn a name into `snake_case`

```python
import re


def snake_case(name: str) -> str:
    name = re.sub(r"[\s-]+", "_", name.strip())                 # spaces and dashes
    name = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", name)      # HTTPResponse -> HTTP_Response
    name = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name)         # customerID -> customer_ID
    return name.lower()


for name in ["customerID", "HTTPResponseCode", "Total Amount", "already_snake"]:
    print(snake_case(name))
```

Output:

```text
customer_id
http_response_code
total_amount
already_snake
```

### Read a log line

```python
import re

LINE = re.compile(
    r"(?P<date>\d{4}-\d{2}-\d{2}) (?P<time>\d{2}:\d{2}:\d{2}) "
    r"(?P<level>DEBUG|INFO|WARNING|ERROR) (?P<message>.*)"
)


def read_line(line: str) -> dict | None:
    m = LINE.fullmatch(line.strip())
    return m.groupdict() if m else None


print(read_line("2026-11-26 10:15:02 ERROR printer is offline"))
print(read_line("not a log line"))
```

Output:

```text
{'date': '2026-11-26', 'time': '10:15:02', 'level': 'ERROR', 'message': 'printer is offline'}
None
```

### Check a username

**Rules:** 6 to 16 characters. It starts with a letter, and ends with a letter or digit. Underscores are allowed in between.

```python
import re


def is_valid_username(name: str) -> bool:
    # first character + 4 to 14 in the middle + last character = 6 to 16
    return re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{4,14}[A-Za-z0-9]", name) is not None


for name in ["ana_silva", "ana silva", "1ana_silva", "ana_silva_", "ana"]:
    print(f"{name:<11}", is_valid_username(name))
```

Output:

```text
ana_silva   True
ana silva   False
1ana_silva  False
ana_silva_  False
ana         False
```

### Shorten repeated letters

`groupby` groups equal items that are **next to each other**. This is called run-length encoding.

```python
from itertools import groupby


def shorten(text: str) -> str:
    return "".join(f"{letter}{len(list(group))}" for letter, group in groupby(text))


print(shorten("aaabccdddd"))
print(repr(shorten("")))
```

Output:

```text
a3b1c2d4
''
```

### Palindrome, first unique letter, most common words

```python
import re
from collections import Counter


def is_palindrome(text: str) -> bool:
    letters = [c.lower() for c in text if c.isalnum()]
    return letters == letters[::-1]


def first_unique(text: str) -> str | None:
    counts = Counter(text)
    return next((c for c in text if counts[c] == 1), None)


def top_words(text: str, k: int) -> list[tuple[str, int]]:
    counts = Counter(re.findall(r"[a-z']+", text.lower()))
    return sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:k]   # ties: A to Z


print(is_palindrome("A man, a plan, a canal: Panama"))
print(first_unique("aabbcdc"))
print(top_words("b a b c a d", 2))
print(Counter("b a b c a d".split()).most_common(2))
```

Output:

```text
True
d
[('a', 2), ('b', 2)]
[('b', 2), ('a', 2)]
```

The last two lines differ on purpose. For equal counts, `most_common` keeps the order in which the words first appeared. If you need A to Z, sort them yourself.

---

## 7. Check before you finish

- [ ] The function **returns** its result. It doesn't only print it.
- [ ] Empty input works.
- [ ] Bad input is skipped or reported, and doesn't stop the program.
- [ ] The order is kept, and the original list isn't changed.
- [ ] Input checks use `fullmatch`, with exact counts such as `{2}` rather than `+`.
- [ ] The result has the right type: `"02"` is text, but `2` is a number.
- [ ] There's no `item in big_list` inside a loop. Use a `set` for that.

---

## 8. Practice

Try each one before you open the answers.

1. How many days are there from `2026-01-31` to `2026-03-01`?
2. Change `"26 Nov 2026"` to `"2026-11-26"`.
3. From a list of dates, keep only the weekends.
4. Find the last day of the month for `2024-02-10`.
5. Count the dates in each month.

<details>
<summary><b>Answers</b></summary>

```python
import calendar
from collections import Counter
from datetime import date, datetime


def days_between(start: str, end: str) -> int:
    return (date.fromisoformat(end) - date.fromisoformat(start)).days


def to_iso(text: str) -> str:
    return datetime.strptime(text, "%d %b %Y").strftime("%Y-%m-%d")


def weekends(dates: list[str]) -> list[str]:
    return [d for d in dates if date.fromisoformat(d).weekday() >= 5]   # 5 = Saturday, 6 = Sunday


def month_end(text: str) -> str:
    d = date.fromisoformat(text)
    return d.replace(day=calendar.monthrange(d.year, d.month)[1]).isoformat()


def count_by_month(dates: list[str]) -> dict[str, int]:
    return dict(Counter(d[:7] for d in dates))


print(days_between("2026-01-31", "2026-03-01"))
print(to_iso("26 Nov 2026"))
print(weekends(["2026-11-28", "2026-11-30"]))
print(month_end("2024-02-10"))
print(count_by_month(["2026-01-03", "2026-01-20", "2026-02-01"]))
```

Output:

```text
29
2026-11-26
['2026-11-28']
2024-02-29
{'2026-01': 2, '2026-02': 1}
```

</details>

**Docs:** [string methods](https://docs.python.org/3/library/stdtypes.html#string-methods) · [`re`](https://docs.python.org/3/library/re.html) · [`datetime`](https://docs.python.org/3/library/datetime.html) · [`zoneinfo`](https://docs.python.org/3/library/zoneinfo.html)
