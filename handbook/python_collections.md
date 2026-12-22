# Collections in Python: Lists, Tuples, Dictionaries and Sets

How to choose a collection, use it, copy it safely and explain it in an interview.
**Requires Python 3.11 or later.** Every example runs on its own.

| You are | Read |
|---|---|
| New to Python | [Python 101, topic 5](https://paramraghavan.github.io/sparksql-awsglue/python-101.html#py-collections) first, then sections 1 to 7 here, in order |
| Looking something up | [Jump to a task](#2-jump-to-a-task) |
| Preparing for an interview | Sections [1](#1-which-one-should-i-use), [7](#7-names-and-copies), [9](#9-how-fast-is-it), then [12](#12-practice) and [13](#13-explain-it-aloud) |

## Contents

1. [Which one should I use?](#1-which-one-should-i-use)
2. [Jump to a task](#2-jump-to-a-task)
3. [Lists](#3-lists)
4. [Tuples](#4-tuples)
5. [Dictionaries](#5-dictionaries)
6. [Sets](#6-sets)
7. [Names and copies](#7-names-and-copies)
8. [Ready-made helpers](#8-ready-made-helpers)
9. [How fast is it?](#9-how-fast-is-it)
10. [Common tasks](#10-common-tasks)
11. [Check before you finish](#11-check-before-you-finish)
12. [Practice](#12-practice)
13. [Explain it aloud](#13-explain-it-aloud)

---

## 1. Which one should I use?

**In short:** use a **list** for items in order, a **dictionary** to look things up by name, a **set** for unique items, and a **tuple** for a small group that stays the same.

| | List | Tuple | Dictionary | Set |
|---|---|---|---|---|
| Looks like | `[1, 2]` | `(1, 2)` | `{"tea": 2}` | `{1, 2}` |
| Think of | A shopping list | A point on a map | A phone book | A guest list |
| Keeps the order you added? | Yes | Yes | Yes | No |
| Can you change it? | Yes | No | Yes | Yes |
| Allows repeats? | Yes | Yes | Values yes, keys no | No |
| Get one item | `a[0]` | `a[0]` | `a["tea"]` | You can't; ask with `in` |
| Empty one | `[]` | `()` | `{}` | `set()` |

Some jobs have a better tool, all in the standard library:

| You want to | Use |
|---|---|
| Count things | `Counter` |
| Group things | `defaultdict(list)` |
| Add and remove at both ends | `deque` |
| Always take the smallest item next | `heapq` |
| Give each value in a record a name | [`dataclass`](python_oop.md#14-dataclasses) |

Not sure? Start with a list. If you keep searching it, change to a dictionary or a set.

---

## 2. Jump to a task

| I want to | Write | More |
|---|---|---|
| Add one item to a list | `a.append(x)` | [Lists](#3-lists) |
| Add every item of another list | `a.extend(b)` | [Lists](#3-lists) |
| Get the last item | `a[-1]` | [Lists](#3-lists) |
| Sort, and keep the original | `sorted(a)` | [Sort](#sort) |
| Sort by one field | `sorted(a, key=lambda x: x["price"])` | [Sort](#sort) |
| Keep only some items | `[x for x in a if x > 0]` | [Filter](#filter-a-list) |
| Remove repeats, keep the order | `list(dict.fromkeys(a))` | [Sets](#6-sets) |
| Read a key that may be missing | `d.get(key, default)` | [Dictionaries](#5-dictionaries) |
| Loop over keys and values | `for k, v in d.items():` | [Dictionaries](#5-dictionaries) |
| Merge two dictionaries | `a \| b` | [Merge](#merge) |
| Sort a dictionary by value | `dict(sorted(d.items(), key=lambda p: p[1]))` | [Dictionaries](#5-dictionaries) |
| Find what two groups share | `a & b` | [Sets](#6-sets) |
| Copy a list | `a.copy()` | [Copies](#7-names-and-copies) |
| Copy a list inside a list | `copy.deepcopy(a)` | [Copies](#7-names-and-copies) |
| Count items | `Counter(a)` | [Helpers](#8-ready-made-helpers) |
| Group items | `defaultdict(list)` | [Helpers](#8-ready-made-helpers) |
| Split a list into pieces | `[a[i:i + n] for i in range(0, len(a), n)]` | [Common tasks](#10-common-tasks) |

In code, write "merge" as `a | b`.

---

## 3. Lists

**In short:** a list keeps items in order. Positions start at 0.

```python
fruits = ["apple", "pear", "fig"]

fruits.append("kiwi")          # add at the end
fruits.insert(1, "plum")       # add at position 1
fruits[0] = "mango"            # replace
print(fruits)

fruits.remove("pear")          # remove the first match, by value
last = fruits.pop()            # remove the last item and return it
print(fruits, last)

print(fruits[0], fruits[-1])   # first, last
print("fig" in fruits, len(fruits))
```

Output:

```text
['mango', 'plum', 'pear', 'fig', 'kiwi']
['mango', 'plum', 'fig'] kiwi
mango fig
True 3
```

### Take a slice

`a[start:stop]` includes `start` and leaves out `stop`. The result is a new list.

```python
days = ["Mon", "Tue", "Wed", "Thu", "Fri"]

print(days[1:3])
print(days[:2], days[-2:])     # first two, last two
print(days[::-1])              # reversed
print(days[3:99])              # a slice past the end isn't an error
```

Output:

```text
['Tue', 'Wed']
['Mon', 'Tue'] ['Thu', 'Fri']
['Fri', 'Thu', 'Wed', 'Tue', 'Mon']
['Thu', 'Fri']
```

### Sort

| | `sorted(a)` | `a.sort()` |
|---|---|---|
| Returns | A new list | `None` |
| Changes `a`? | No | Yes |
| Works on | Anything you can loop over | Lists only |

```python
orders = [
    {"item": "lamp", "price": 30},
    {"item": "desk", "price": 120},
    {"item": "chair", "price": 30},
]

by_price = sorted(orders, key=lambda order: order["price"])
print([order["item"] for order in by_price])

# Highest price first; for equal prices, by name.
ranked = sorted(orders, key=lambda order: (-order["price"], order["item"]))
print([order["item"] for order in ranked])
```

Output:

```text
['lamp', 'chair', 'desk']
['desk', 'chair', 'lamp']
```

Python's sort is **stable**: items that compare equal keep their original order. That is why `lamp` stays before `chair` in the first result.

### Filter a list

```python
readings = [18, -1, 21, -1, 19]

valid = [r for r in readings if r >= 0]
print(valid)
```

Output:

```text
[18, 21, 19]
```

**Watch out:**

- **`a = a.sort()` loses your list.** `sort()`, `append()`, `extend()` and `reverse()` change the list and return `None`.
- **`append` or `extend`?** `[1].append([2, 3])` gives `[1, [2, 3]]`. `[1].extend([2, 3])` gives `[1, 2, 3]`.
- **Don't remove items from a list while you loop over it.** Python skips some of them. Build a new list instead, as above.

```python
numbers = [2, 4, 6, 7]
for n in numbers:
    if n % 2 == 0:
        numbers.remove(n)      # changes the list during the loop
print(numbers)                 # 4 was skipped
```

Output:

```text
[4, 7]
```

---

## 4. Tuples

**In short:** a tuple is a small group of values that stays the same.

```python
point = (3, 7)
x, y = point                       # unpack into two names
print(x, y)

x, y = y, x                        # swap
print(x, y)

first, *rest = [10, 20, 30]        # * takes everything that's left
print(first, rest)


def low_and_high(values):
    return min(values), max(values)   # returns one tuple


low, high = low_and_high([4, 9, 2])
print(low, high)
```

Output:

```text
3 7
7 3
10 [20, 30]
2 9
```

### Give the positions names

`row[2]` is hard to read. A `NamedTuple` is still a tuple, but each position has a name:

```python
from typing import NamedTuple


class Book(NamedTuple):
    title: str
    pages: int


book = Book("Garden Birds", 210)
print(book.title, book.pages)
print(book[1])                     # positions still work
print(book)
```

Output:

```text
Garden Birds 210
210
Book(title='Garden Birds', pages=210)
```

If the values need to change, use a [`dataclass`](python_oop.md#14-dataclasses).

**Watch out:**

- **One item needs a comma:** `(5,)` is a tuple. `(5)` is just the number 5.
- **A tuple can hold a list, and that list can still change.** The tuple only fixes which objects it holds.

```python
team = ("Blue", ["Mia"])
team[1].append("Raj")
print(team)
```

Output:

```text
('Blue', ['Mia', 'Raj'])
```

---

## 5. Dictionaries

**In short:** a dictionary finds a value by its key, however many keys there are.

```python
stock = {"pen": 12, "book": 5}

stock["bag"] = 3                   # add
stock["pen"] = 10                  # change
print(stock)

print(stock["book"])
print(stock.get("ruler"))          # missing: None, no error
print(stock.get("ruler", 0))       # missing: your own default
print("pen" in stock)              # checks the keys

sold = stock.pop("bag")            # remove the key and return its value
print(sold)

for item, count in stock.items():
    print(item, count)
```

Output:

```text
{'pen': 10, 'book': 5, 'bag': 3}
5
None
0
True
3
pen 10
book 5
```

### `d[key]` or `d.get(key)`?

| Use | When the key |
|---|---|
| `d[key]` | Must be there. A missing key is a mistake, and you want the `KeyError` |
| `d.get(key, default)` | May be missing, and that's fine |

`get()` can hide a spelling mistake in a key, so don't use it everywhere.

### Order and sorting

A dictionary keeps the order in which you added the keys. It doesn't sort them.

```python
points = {"Raj": 20, "Mia": 12, "Lee": 25}

print(list(points))                                      # keys, in the order added
print(sorted(points))                                    # keys, sorted
print(sorted(points.items(), key=lambda pair: pair[1]))  # pairs, by value
print(max(points, key=points.get))                       # key with the highest value
```

Output:

```text
['Raj', 'Mia', 'Lee']
['Lee', 'Mia', 'Raj']
[('Mia', 12), ('Raj', 20), ('Lee', 25)]
Lee
```

### Merge

```python
defaults = {"color": "blue", "size": "M"}
choices = {"size": "L"}

print(defaults | choices)          # a new dictionary; the right side wins
print(defaults)                    # unchanged
```

Output:

```text
{'color': 'blue', 'size': 'L'}
{'color': 'blue', 'size': 'M'}
```

To change `defaults` itself, use `defaults |= choices` or `defaults.update(choices)`.

### What can be a key?

A key must be **hashable**. Python turns the key into a number, its hash, to find the right place quickly.

| Works as a key | Doesn't work |
|---|---|
| Text, numbers, `True`, `None` | Lists |
| A tuple, if everything in it is hashable | Dictionaries |
| `frozenset` | Sets |

```python
seats = {("A", 1): "Mia"}          # row and seat number
print(seats[("A", 1)])

try:
    seats[["A", 2]] = "Raj"
except TypeError as error:
    print(type(error).__name__)
```

Output:

```text
Mia
TypeError
```

**Watch out:**

- **Don't add or remove keys while you loop over a dictionary.** Python stops with a `RuntimeError`. Loop over a copy: `for key in list(d):`.
- **`1`, `1.0` and `True` are the same key,** because they are equal.
- **`dict.fromkeys(["a", "b"], [])` gives both keys the same list.** Use `{k: [] for k in ["a", "b"]}`.

---

## 6. Sets

**In short:** a set holds unique items and answers "is it in there?" very quickly.

```python
monday = {"Mia", "Raj", "Lee"}
tuesday = {"Raj", "Lee", "Ana"}

print(sorted(monday & tuesday))    # in both
print(sorted(monday | tuesday))    # in either
print(sorted(monday - tuesday))    # only on Monday
print(sorted(monday ^ tuesday))    # on one day, not both
print({"Raj"} <= monday)           # is every item also in monday?
```

Output:

```text
['Lee', 'Raj']
['Ana', 'Lee', 'Mia', 'Raj']
['Mia']
['Ana', 'Mia']
True
```

A set has no order, so the examples use `sorted()` to print one.

### Remove repeats

```python
visits = ["Raj", "Mia", "Raj", "Ana"]

print(len(set(visits)))            # how many different people
print(list(dict.fromkeys(visits))) # no repeats, same order
```

Output:

```text
3
['Raj', 'Mia', 'Ana']
```

**Watch out:**

- **`{}` is an empty dictionary.** An empty set is `set()`.
- **`remove()` fails if the item is missing.** `discard()` doesn't.
- **A set can't hold a list or another set.** Use a tuple or a `frozenset`, which is a set that can't change.

---

## 7. Names and copies

**In short:** `b = a` doesn't copy anything. It gives the same object a second name.

| You write | You get | Lists inside |
|---|---|---|
| `b = a` | The same object, with two names | Shared |
| `b = a.copy()`, `a[:]` or `list(a)` | A new outer object: a **shallow** copy | Shared |
| `b = copy.deepcopy(a)` | New objects all the way down | Separate |

```python
import copy

plan = [["Mon", 1], ["Tue", 2]]

same = plan
shallow = plan.copy()
deep = copy.deepcopy(plan)

plan.append(["Wed", 3])            # changes the outer list
plan[0][1] = 99                    # changes an inner list

print(same)
print(shallow)
print(deep)
```

Output:

```text
[['Mon', 99], ['Tue', 2], ['Wed', 3]]
[['Mon', 99], ['Tue', 2]]
[['Mon', 1], ['Tue', 2]]
```

`shallow` missed the new day but still saw the 99, because it shares the inner lists.

### `==` or `is`?

```python
a = [1, 2]
b = [1, 2]

print(a == b)                      # same contents?
print(a is b)                      # same object?
```

Output:

```text
True
False
```

Use `==` to compare values. Use `is` for `None`: `if result is None`.

**Watch out:**

- **`[[0] * 3] * 2` repeats one inner list.** Change one row and both change.
- **A list as a default value is shared between calls.** Use `None`, then create the list inside the function.

```python
wrong = [[0] * 3] * 2
wrong[0][0] = 1
print(wrong)

right = [[0] * 3 for _ in range(2)]
right[0][0] = 1
print(right)


def add_tag(tag, tags=None):
    if tags is None:
        tags = []                  # a new list for each call
    tags.append(tag)
    return tags


print(add_tag("new"), add_tag("sale"))
```

Output:

```text
[[1, 0, 0], [1, 0, 0]]
[[1, 0, 0], [0, 0, 0]]
['new'] ['sale']
```

---

## 8. Ready-made helpers

### Count with `Counter`

```python
from collections import Counter

votes = Counter(["tea", "coffee", "tea", "juice", "tea", "coffee"])

print(votes["tea"], votes["water"])   # a missing item counts as 0
print(votes.most_common(2))
```

Output:

```text
3 0
[('tea', 3), ('coffee', 2)]
```

### Group with `defaultdict`

```python
from collections import defaultdict

books = [("history", "Old Maps"), ("nature", "Garden Birds"), ("history", "Early Trains")]

by_topic = defaultdict(list)       # a missing key starts as an empty list
for topic, title in books:
    by_topic[topic].append(title)

print(dict(by_topic))
```

Output:

```text
{'history': ['Old Maps', 'Early Trains'], 'nature': ['Garden Birds']}
```

**Watch out:** reading a missing key with `by_topic["art"]` **adds** it. To check without adding, use `"art" in by_topic` or `by_topic.get("art")`.

### Both ends with `deque`

```python
from collections import deque

queue = deque(["first", "second"])
queue.append("third")              # join at the back
print(queue.popleft())             # leave from the front

recent = deque(maxlen=3)           # keeps only the last three
for page in ["home", "news", "shop", "cart"]:
    recent.append(page)
print(list(recent))
```

Output:

```text
first
['news', 'shop', 'cart']
```

Use a list as a **stack** (last in, first out) with `append()` and `pop()`. Use a deque as a **queue** (first in, first out), because `list.pop(0)` has to move every other item.

### Smallest first with `heapq`

```python
import heapq

tasks = []
heapq.heappush(tasks, (3, "water plants"))
heapq.heappush(tasks, (1, "pay rent"))
heapq.heappush(tasks, (2, "buy milk"))

print(heapq.heappop(tasks))        # lowest number first
print(heapq.nlargest(2, [40, 10, 30, 20]))
```

Output:

```text
(1, 'pay rent')
[40, 30]
```

**Watch out:** only `tasks[0]` is certain to be the smallest. The rest of the list isn't sorted. If two priorities are equal, Python compares the next value in the tuple, so add a counter when that value can't be compared, such as a dictionary.

---

## 9. How fast is it?

**In short:** a list has to search item by item. A set or dictionary goes almost straight to the item.

`O(1)` means about the same time for any size. `O(n)` means ten times the items, ten times the work. See [Big O](big_o_notation.md) for more.

| Action | List | Dictionary or set | `deque` |
|---|---|---|---|
| Get by position | O(1) | Not possible | O(1) at the ends, O(n) in the middle |
| Get by key | Not possible | O(1), dictionary only | Not possible |
| `x in a` | O(n) | O(1) | O(n) |
| Add at the end | O(1) | O(1) | O(1) |
| Add or remove at the start | O(n) | Doesn't apply | O(1) |
| Remove by value or key | O(n) | O(1) | O(n) |
| Sort with `sorted()` | O(n log n) | O(n log n) | O(n log n) |

- Dictionary and set times are **averages**. The worst case is O(n), but it's rare.
- Adding to the end of a list is O(1) **amortized**: now and then Python needs more room and copies the list, but it's rare enough that the average stays small.
- Tuples have the same speed as lists for reading.

See it for yourself. The times depend on your computer, so this example only prints which one won:

```python
from timeit import timeit

numbers = list(range(100_000))
lookup = set(numbers)

list_time = timeit(lambda: 99_999 in numbers, number=100)
set_time = timeit(lambda: 99_999 in lookup, number=100)

print("The set was faster:", set_time < list_time)
print("More than 100 times faster:", list_time / set_time > 100)
```

Output:

```text
The set was faster: True
More than 100 times faster: True
```

**Watch out:** building the set takes O(n) too. Build it **once**, before the loop. `if x in set(numbers)` inside a loop builds it again every time.

---

## 10. Common tasks

### Split a list into pieces

```python
def pieces(items, size):
    return [items[i:i + size] for i in range(0, len(items), size)]


print(pieces([1, 2, 3, 4, 5, 6, 7], 3))
```

Output:

```text
[[1, 2, 3], [4, 5, 6], [7]]
```

Python 3.12 added `itertools.batched`, which does this and gives you tuples.

### Turn a list of records into a lookup

Searching a list for each ID is slow. Build a dictionary once:

```python
products = [
    {"id": 7, "name": "lamp"},
    {"id": 9, "name": "desk"},
]

by_id = {product["id"]: product for product in products}
print(by_id[9]["name"])
```

Output:

```text
desk
```

If an ID appears twice, the last record wins.

### Join two lists of records

```python
products = {7: "lamp", 9: "desk"}
orders = [(1, 7), (2, 9), (3, 4)]          # order number, product ID

for order, product_id in orders:
    print(order, products.get(product_id, "unknown product"))
```

Output:

```text
1 lamp
2 desk
3 unknown product
```

### Add up totals by group

```python
from collections import defaultdict

sales = [("north", 10), ("south", 4), ("north", 6)]

totals = defaultdict(int)          # a missing key starts at 0
for region, amount in sales:
    totals[region] += amount

print(dict(totals))
```

Output:

```text
{'north': 16, 'south': 4}
```

### Swap keys and values

```python
codes = {"red": 1, "green": 2}
print({number: color for color, number in codes.items()})
```

Output:

```text
{1: 'red', 2: 'green'}
```

This only works if the values are hashable. If a value repeats, the last key wins.

### Flatten a list of lists

```python
weeks = [[1, 2], [3], []]
print([day for week in weeks for day in week])
```

Output:

```text
[1, 2, 3]
```

### Turn rows into columns

```python
rows = [("Mia", 90), ("Raj", 75)]
names, marks = zip(*rows)
print(names, marks)
```

Output:

```text
('Mia', 'Raj') (90, 75)
```

---

## 11. Check before you finish

- [ ] Do I search this list again and again? Use a set or dictionary.
- [ ] Does the order matter? Don't rely on a set.
- [ ] Can a key be missing? Decide between `d[key]` and `d.get(key)`.
- [ ] Did I store the result of `sort()` or `append()` by mistake?
- [ ] Do two names point to the same list?
- [ ] Do I change a collection while looping over it?
- [ ] Does it work when the collection is empty? `max([])` fails; `max([], default=0)` gives 0.

---

## 12. Practice

Try each one before you open the answer.

### Warm up

1. From `[4, 8, 15, 16, 23, 42]`, print the first two items, the last item, and the list reversed.
2. Count how often each word appears in `"the cat and the dog and the bird"`.
3. From `{"tea": 2, "cake": 4, "soup": 5}`, print the names that cost more than 3.

<details>
<summary>Answers</summary>

```python
from collections import Counter

numbers = [4, 8, 15, 16, 23, 42]
print(numbers[:2], numbers[-1], numbers[::-1])

print(dict(Counter("the cat and the dog and the bird".split())))

prices = {"tea": 2, "cake": 4, "soup": 5}
print([name for name, price in prices.items() if price > 3])
```

Output:

```text
[4, 8] 42 [42, 23, 16, 15, 8, 4]
{'the': 3, 'cat': 1, 'and': 2, 'dog': 1, 'bird': 1}
['cake', 'soup']
```

</details>

### Next step

4. Write `group_by_first_letter(words)`. For `["pear", "plum", "fig"]` it returns `{"p": ["pear", "plum"], "f": ["fig"]}`.
5. Write `missing(expected, found)`. It returns the expected names that weren't found, in their original order.

<details>
<summary>Answers</summary>

```python
from collections import defaultdict


def group_by_first_letter(words):
    groups = defaultdict(list)
    for word in words:
        groups[word[0]].append(word)
    return dict(groups)


def missing(expected, found):
    found = set(found)             # build the set once
    return [name for name in expected if name not in found]


print(group_by_first_letter(["pear", "plum", "fig"]))
print(missing(["Mia", "Raj", "Lee"], ["Raj"]))
```

Output:

```text
{'p': ['pear', 'plum'], 'f': ['fig']}
['Mia', 'Lee']
```

`group_by_first_letter` fails on an empty word, because `""[0]` doesn't exist. How would you handle that?

</details>

### Interview

6. **Two sum.** Return the positions of the two numbers that add up to a target. Look at each number once.
7. **First item that appears only once.** For `["a", "b", "a", "c"]`, return `"b"`. If there is none, return `None`.
8. **Group anagrams.** Put words with the same letters together: `["tea", "eat", "tan", "ate"]`.
9. **Most recent items.** Build a small cache that holds two items and drops the one used longest ago.

<details>
<summary>Answers</summary>

```python
from collections import Counter, OrderedDict, defaultdict


def two_sum(numbers, target):
    seen = {}                               # number -> position
    for i, number in enumerate(numbers):
        if target - number in seen:
            return [seen[target - number], i]
        seen[number] = i
    return None


def first_unique(items):
    counts = Counter(items)
    return next((item for item in items if counts[item] == 1), None)


def group_anagrams(words):
    groups = defaultdict(list)
    for word in words:
        groups["".join(sorted(word))].append(word)
    return list(groups.values())


class RecentCache:
    def __init__(self, size):
        self.size = size
        self.items = OrderedDict()

    def get(self, key):
        if key not in self.items:
            return None
        self.items.move_to_end(key)         # now the most recently used
        return self.items[key]

    def put(self, key, value):
        self.items[key] = value
        self.items.move_to_end(key)
        if len(self.items) > self.size:
            self.items.popitem(last=False)  # drop the oldest


print(two_sum([3, 8, 5, 2], 7))
print(first_unique(["a", "b", "a", "c"]), first_unique(["a", "a"]))
print(group_anagrams(["tea", "eat", "tan", "ate"]))

cache = RecentCache(2)
cache.put("a", 1)
cache.put("b", 2)
cache.get("a")                              # "b" is now the oldest
cache.put("c", 3)
print(list(cache.items))
```

Output:

```text
[2, 3]
b None
[['tea', 'eat', 'ate'], ['tan']]
['a', 'c']
```

| Problem | Time | Extra memory |
|---|---|---|
| Two sum | O(n) on average | O(n) |
| First unique | O(n) on average | O(n) |
| Group anagrams, `n` words of length `k` | O(n × k log k) | O(n × k) |
| Cache, each `get` or `put` | O(1) on average | O(size) |

</details>

For more problems, see the [algorithms notebook](../dsa/python_algorithms_notebook.md).

---

## 13. Explain it aloud

Say your answer first, then open it. Aim for two or three sentences.

<details>
<summary>List or tuple?</summary>

A list can change, so I use it for a collection that grows or shrinks. A tuple can't, so I use it for a fixed group of values, such as a point. A tuple can also be a dictionary key, if everything in it is hashable.

**They may ask next:** can a tuple change? Its items can't be replaced, but a list inside it can still change.

</details>

<details>
<summary>How does a dictionary find a value so quickly?</summary>

It calculates the key's hash, a number, and uses it to go almost straight to the right place in a table. If two keys land in the same place, Python checks further places and compares keys with `==`. Lookups are O(1) on average and O(n) in the worst case.

**They may ask next:** why can't a list be a key? A list can change. If its hash changed with it, Python would look in the wrong place.

</details>

<details>
<summary>Are dictionaries ordered?</summary>

Yes. Since Python 3.7, the language guarantees that they keep the order in which keys were added. They aren't sorted. Changing a value keeps the key's place; deleting it and adding it again moves it to the end.

</details>

<details>
<summary>Shallow copy or deep copy?</summary>

A shallow copy makes a new outer object but shares everything inside it. A deep copy also copies the objects inside. I use a shallow copy for a flat list, and a deep copy only when I need to change nested data separately, because it takes more time and memory.

</details>

<details>
<summary>When would you use a set instead of a list?</summary>

When I need unique items, or when I check membership many times. `in` is O(1) on average for a set and O(n) for a list. I give up order, repeats and positions, and the items must be hashable.

</details>

<details>
<summary>Why is adding to the end of a list fast, but adding at the start slow?</summary>

A list stores its references side by side, with some spare room at the end. Adding at the end usually fills a free place. Adding at the start moves every item along by one, which is O(n). If I need both ends, I use a `deque`.

</details>

<details>
<summary>What is wrong with <code>def add(item, items=[])</code>?</summary>

Python creates the default list once, when it defines the function. Every call that uses the default shares it, so items from earlier calls are still there. I use `items=None` and create the list inside.

</details>

---

**Go deeper:** [linked lists, trees, graphs and tries](notes/python_data_structures_interview_handbook.md#14-custom-structures-what-python-gives-you) · [equality and hashing in your own classes](python_oop.md#13-equality-and-hashing)

**Docs:** [data structures tutorial](https://docs.python.org/3/tutorial/datastructures.html) · [`collections`](https://docs.python.org/3/library/collections.html) · [`heapq`](https://docs.python.org/3/library/heapq.html) · [`copy`](https://docs.python.org/3/library/copy.html) · [time costs](https://wiki.python.org/moin/TimeComplexity)

Next: [Functions](python_functions.md) · Back to [Start here](START_HERE.md)
