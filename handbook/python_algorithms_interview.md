# Big-O and Algorithm Patterns for Python Interviews

How to recognize the kind of problem, write a clean solution, and say how fast it is.
**Requires Python 3.11 or later.** Every example runs on its own.

| You have | Read |
|---|---|
| One evening | [Big-O](#1-big-o-in-one-table), [which pattern?](#3-which-pattern) and [how to work through a problem](#2-how-to-work-through-a-problem) |
| Two weeks | One pattern a day, then its problems in [the practice plan](#13-practice-plan) |
| A question about one topic | [Big-O in depth](big_o_notation.md) · [all algorithms](standardized_coding_test/algorithms.md) · [data structures](notes/python_data_structures_interview_handbook.md) |

## Contents

1. [Big-O in one table](#1-big-o-in-one-table)
2. [How to work through a problem](#2-how-to-work-through-a-problem)
3. [Which pattern?](#3-which-pattern)
4. [Dictionary or set](#4-dictionary-or-set)
5. [Two pointers](#5-two-pointers)
6. [Sliding window](#6-sliding-window)
7. [Binary search](#7-binary-search)
8. [Stack](#8-stack)
9. [Heap and intervals](#9-heap-and-intervals)
10. [Trees, graphs and grids](#10-trees-graphs-and-grids)
11. [Backtracking](#11-backtracking)
12. [Dynamic programming](#12-dynamic-programming)
13. [Practice plan](#13-practice-plan)
14. [Check before you finish](#14-check-before-you-finish)

---

## 1. Big-O in one table

Big-O says how the work **grows** when the input grows. It isn't a time in seconds.

| Big-O | Ten times the data means | Example | OK up to about |
|---|---|---|---|
| O(1) | The same work | `d[key]`, `x in a_set`, `items.append(x)` | Any size |
| O(log n) | A few more steps | Binary search | Any size |
| O(n) | 10 times | One loop, `sum`, `x in a_list` | 10,000,000 |
| O(n log n) | A little more than 10 times | `sorted(items)` | 1,000,000 |
| O(n²) | 100 times | A loop in a loop | 3,000 |
| O(2ⁿ) | Out of reach | Every subset | 20 |
| O(n!) | Out of reach | Every order | 10 |

The last column is a rough guide for a few seconds of plain Python. Use it backwards: if the problem says "up to 100,000 items", O(n²) is too slow.

**How to read it from code:**

- One step after another: keep the larger one. O(n) + O(n²) is O(n²).
- A loop **inside** a loop: multiply.
- The problem halves each time: O(log n).
- Hidden loops count: `in`, `.count()`, `.index()`, a slice and `sum()` on a list are all O(n).
- **Memory** counts too. Say both.

---

## 2. How to work through a problem

1. **Repeat the problem** in your own words. Ask: can it be empty? Repeats? Negative numbers? How large?
2. **Do one example by hand.**
3. **Name the simple solution** and its Big-O, even if it is slow.
4. **Look for the pattern** in the next table. Say why it fits.
5. **Write it**, and talk while you write. Use good names.
6. **Test it by hand**: your example, then empty, one item, all equal.
7. **Say time and memory**, and what you would improve.

Stuck? Ask yourself: would **sorting** help? Would a **dictionary** help? What do I calculate twice?

---

## 3. Which pattern?

| The problem says | Try | Section |
|---|---|---|
| "Have I seen this?", count, group, pairs | A dictionary or a set | [4](#4-dictionary-or-set) |
| Sorted list, pairs, palindrome | Two pointers | [5](#5-two-pointers) |
| The longest or best **run of neighbors** | A sliding window | [6](#6-sliding-window) |
| Sums of many ranges, or a slice with a given sum | Running totals | [6](#6-sliding-window) |
| Sorted, or "the smallest value that works" | Binary search | [7](#7-binary-search) |
| Brackets, "the next larger one", undo | A stack | [8](#8-stack) |
| The k largest, or always the smallest next | A heap | [9](#9-heap-and-intervals) |
| Meetings, times that overlap | Sort by start | [9](#9-heap-and-intervals) |
| The **shortest** way, levels, a grid | Breadth-first search (BFS) | [10](#10-trees-graphs-and-grids) |
| All paths, connected areas, trees | Depth-first search (DFS) | [10](#10-trees-graphs-and-grids) |
| All combinations, all orders | Backtracking | [11](#11-backtracking) |
| "How many ways", the best result, choices that depend on earlier ones | Dynamic programming | [12](#12-dynamic-programming) |

---

## 4. Dictionary or set

**Signal:** you compare each item with all the others.

```python
from collections import defaultdict


def two_sum(numbers, target):
    """Return the positions of two numbers that add up to target, or None."""
    seen = {}                                  # number -> position
    for position, number in enumerate(numbers):
        if target - number in seen:            # look first, then store
            return seen[target - number], position
        seen[number] = position
    return None


def group_anagrams(words):
    groups = defaultdict(list)
    for word in words:
        groups["".join(sorted(word))].append(word)
    return list(groups.values())


print(two_sum([3, 2, 4], 6), two_sum([3, 3], 6), two_sum([1], 2))
print(group_anagrams(["tea", "cat", "eat"]))
```

Output:

```text
(1, 2) (0, 1) None
[['tea', 'eat'], ['cat']]
```

Time O(n), memory O(n), for `two_sum`.

---

## 5. Two pointers

**Signal:** the list is sorted, or you compare both ends.

```python
def pair_in_sorted(numbers, target):
    left, right = 0, len(numbers) - 1
    while left < right:
        total = numbers[left] + numbers[right]
        if total == target:
            return left, right
        if total < target:
            left += 1                  # too small: take a larger one
        else:
            right -= 1                 # too large: take a smaller one
    return None


def move_zeros(numbers):
    """Move all zeros to the end, in the same list."""
    place = 0
    for position, number in enumerate(numbers):
        if number != 0:
            numbers[place], numbers[position] = numbers[position], numbers[place]
            place += 1
    return numbers


print(pair_in_sorted([1, 3, 4, 8], 11), pair_in_sorted([1, 2], 9))
print(move_zeros([0, 5, 0, 7]))
```

Output:

```text
(1, 3) None
[5, 7, 0, 0]
```

Time O(n), memory O(1).

---

## 6. Sliding window

**Signal:** the best run of **neighbors**. Move the right end forward. When the window breaks the rule, move the left end.

```python
def longest_without_repeat(text):
    last = {}                                      # letter -> its last position
    start = best = 0
    for position, letter in enumerate(text):
        if last.get(letter, -1) >= start:          # it is inside the window
            start = last[letter] + 1
        last[letter] = position
        best = max(best, position - start + 1)
    return best


def moving_average(numbers, size):
    if not 1 <= size <= len(numbers):
        return []
    total = sum(numbers[:size])
    averages = [total / size]                      # the first window
    for position in range(size, len(numbers)):
        total += numbers[position] - numbers[position - size]
        averages.append(total / size)
    return averages


print(longest_without_repeat("abcabcbb"), longest_without_repeat("abba"), longest_without_repeat(""))
print(moving_average([10, 20, 30, 40], 3))
```

Output:

```text
3 2 0
[20.0, 30.0]
```

**Running totals** answer a different question: how many slices add up to a target? This also works with negative numbers, where a window fails.

```python
from collections import Counter


def slices_with_sum(numbers, target):
    seen = Counter({0: 1})                         # total so far -> how often
    total = count = 0
    for number in numbers:
        total += number
        count += seen[total - target]
        seen[total] += 1
    return count


print(slices_with_sum([1, 2, 3], 3), slices_with_sum([1, -1, 0], 0))
```

Output:

```text
2 3
```

---

## 7. Binary search

**Signal:** the data is sorted, or a "no, no, yes, yes" question has one turning point.

```python
from bisect import bisect_left


def find(numbers, wanted):
    position = bisect_left(numbers, wanted)
    found = position < len(numbers) and numbers[position] == wanted
    return position if found else -1


def smallest_that_works(low, high, works):
    """works(x) is False up to some point, then always True. high must work."""
    while low < high:
        middle = (low + high) // 2
        if works(middle):
            high = middle              # it may be the answer: keep it
        else:
            low = middle + 1
    return low


def ship_capacity(weights, days):
    """The smallest ship that carries all weights, in order, within the days."""
    def works(capacity):
        used, load = 1, 0
        for weight in weights:
            if load + weight > capacity:
                used, load = used + 1, 0
            load += weight
        return used <= days
    return smallest_that_works(max(weights), sum(weights), works)


print(find([1, 3, 5], 3), find([1, 3, 5], 4), find([], 1))
print(ship_capacity([1, 2, 3, 4, 5], days=3))
```

Output:

```text
1 -1 -1
6
```

Time O(log n) for `find`.

---

## 8. Stack

**Signal:** the last one opened is the first one closed. Or: each item waits for something larger.

```python
def balanced(text):
    pairs = {")": "(", "]": "[", "}": "{"}
    open_ones = []
    for letter in text:
        if letter in pairs.values():
            open_ones.append(letter)
        elif letter in pairs:
            if not open_ones or open_ones.pop() != pairs[letter]:
                return False
    return not open_ones                     # nothing may stay open


def days_until_warmer(temperatures):
    waiting, answer = [], [0] * len(temperatures)
    for day, temperature in enumerate(temperatures):
        while waiting and temperatures[waiting[-1]] < temperature:
            earlier = waiting.pop()
            answer[earlier] = day - earlier
        waiting.append(day)
    return answer


print(balanced("([]{})"), balanced("(]"), balanced("(("))
print(days_until_warmer([20, 22, 19, 25]))
```

Output:

```text
True False False
[1, 2, 1, 0]
```

Both are O(n): each item goes in once and out once.

---

## 9. Heap and intervals

```python
import heapq


def k_largest(numbers, k):
    heap = []
    for number in numbers:
        heapq.heappush(heap, number)
        if len(heap) > k:
            heapq.heappop(heap)              # drop the smallest
    return sorted(heap, reverse=True)


def merge(intervals):
    merged = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:          # touches or overlaps the last one
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return merged


def rooms_needed(meetings):
    ends = []                                          # when each used room is free
    for start, end in sorted(meetings):
        if ends and ends[0] <= start:
            heapq.heapreplace(ends, end)               # use that room again
        else:
            heapq.heappush(ends, end)
    return len(ends)


print(k_largest([4, 9, 1, 7], 2))                       # O(n log k)
print(merge([[1, 3], [8, 10], [2, 6]]))                 # O(n log n)
print(rooms_needed([(9, 11), (10, 12), (11, 13)]))      # O(n log n)
```

Output:

```text
[9, 7]
[[1, 6], [8, 10]]
2
```

---

## 10. Trees, graphs and grids

**BFS** uses a queue and finds the **shortest** way when every step costs the same. **DFS** goes deep first. Always remember where you have been.

```python
from collections import deque


def shortest_path(graph, start, goal):
    queue, came_from = deque([start]), {start: None}
    while queue:
        place = queue.popleft()
        if place == goal:
            path = []
            while place is not None:
                path.append(place)
                place = came_from[place]
            return path[::-1]
        for neighbor in graph[place]:
            if neighbor not in came_from:       # mark it when you add it
                came_from[neighbor] = place
                queue.append(neighbor)
    return None


def count_islands(grid):
    land = {(r, c) for r, row in enumerate(grid) for c, cell in enumerate(row) if cell == "#"}
    islands = 0
    while land:
        islands += 1
        stack = [land.pop()]
        while stack:                            # DFS without recursion
            r, c = stack.pop()
            for place in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if place in land:
                    land.remove(place)
                    stack.append(place)
    return islands


graph = {"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": ["E"], "E": []}
print(shortest_path(graph, "A", "E"), shortest_path(graph, "E", "A"))
print(count_islands(["##.", "..#", "#.#"]))
```

Output:

```text
['A', 'B', 'D', 'E'] None
3
```

**Trees:** the answer for a node usually comes from the answers of its two children.

```python
from dataclasses import dataclass


@dataclass
class Node:
    value: int
    left: "Node | None" = None
    right: "Node | None" = None


def depth(node):
    return 0 if node is None else 1 + max(depth(node.left), depth(node.right))


def is_search_tree(node, low=float("-inf"), high=float("inf")):
    if node is None:
        return True
    return (low < node.value < high
            and is_search_tree(node.left, low, node.value)
            and is_search_tree(node.right, node.value, high))


good = Node(5, Node(3), Node(8, Node(6)))
bad = Node(5, Node(3), Node(8, Node(4)))         # 4 is on the right side of 5
print(depth(good), is_search_tree(good), is_search_tree(bad))
```

Output:

```text
3 True False
```

**Some must come before others?** (courses, build steps)

```python
from graphlib import CycleError, TopologicalSorter

print(list(TopologicalSorter({"bake": {"mix"}, "mix": {"buy"}}).static_order()))
try:
    list(TopologicalSorter({"a": {"b"}, "b": {"a"}}).static_order())
except CycleError:
    print("a circle: impossible")
```

Output:

```text
['buy', 'mix', 'bake']
a circle: impossible
```

An interviewer may ask you to write it by hand: count what each item waits for, and start with those that wait for nothing.

If the steps have different costs, use Dijkstra's algorithm: [see the example](standardized_coding_test/algorithms.md).

---

## 11. Backtracking

**Signal:** list **all** solutions. Choose, go on, take the choice back.

```python
def subsets_with_sum(numbers, target):
    """All ways to pick numbers (1 or more, no repeats) that add up to target."""
    numbers = sorted(numbers)
    found, chosen = [], []

    def explore(start, left):
        if left == 0:
            found.append(chosen.copy())              # a copy: chosen keeps changing
            return
        for position in range(start, len(numbers)):
            if numbers[position] > left:
                break                                # all later ones are larger too
            chosen.append(numbers[position])         # choose
            explore(position + 1, left - numbers[position])
            chosen.pop()                             # take it back

    explore(0, target)
    return found


print(subsets_with_sum([1, 2, 3, 4, 5], 6))
```

Output:

```text
[[1, 2, 3], [1, 5], [2, 4]]
```

Time O(2ⁿ) in the worst case. For all orders or combinations without a rule, use [`itertools`](python_iterators_generators.md#5-itertools-ready-made-loops).

---

## 12. Dynamic programming

**Signal:** the best answer comes from the answers to smaller versions of the same problem, and those repeat.

1. Say in one sentence what the function returns: "the fewest coins for this amount".
2. Say how it comes from smaller amounts.
3. Say where it stops.
4. Write it with recursion and `@cache`. Turn it into a loop if you need to.

```python
from functools import cache


def fewest_coins(coins, amount):
    @cache
    def fewest(left):
        if left == 0:
            return 0
        return min((1 + fewest(left - coin) for coin in coins if coin <= left),
                   default=float("inf"))
    result = fewest(amount)
    return -1 if result == float("inf") else result


def fewest_coins_loop(coins, amount):
    best = [0] + [float("inf")] * amount            # best[a] = fewest coins for a
    for a in range(1, amount + 1):
        for coin in coins:
            if coin <= a:
                best[a] = min(best[a], best[a - coin] + 1)
    return -1 if best[amount] == float("inf") else best[amount]


print(fewest_coins((1, 3, 4), 6), fewest_coins((5,), 3))
print(fewest_coins_loop((1, 3, 4), 6), fewest_coins_loop((5,), 3))


def longest_common(a, b):
    """The length of the longest text that is left after deleting letters from both."""
    row = [0] * (len(b) + 1)
    for x in a:
        previous = 0
        for position, y in enumerate(b, start=1):
            previous, row[position] = row[position], (
                previous + 1 if x == y else max(row[position], row[position - 1]))
    return row[-1]


print(longest_common("planet", "plate"))
```

Output:

```text
2 -1
2 -1
4
```

Time: number of different states × work for each. For the coins: O(amount × coins).

**Watch out:** taking the largest coin first is wrong here. For 6 it gives 4 + 1 + 1, but 3 + 3 is better. And recursion stops after about 1,000 levels, so use the loop for large amounts.

---

## 13. Practice plan

Do the first column of every row before you go to the second. Give yourself 20 minutes, then read the solution, and try again two days later.

| Pattern | Easy | Medium | Hard |
|---|---|---|---|
| Dictionary, set | Two Sum | Group Anagrams | Longest Consecutive Sequence (rated medium) |
| Two pointers | Valid Palindrome | 3Sum | Trapping Rain Water |
| Sliding window | Best Time to Buy and Sell Stock | Longest Substring Without Repeating Characters | Minimum Window Substring |
| Binary search | Binary Search | Koko Eating Bananas | Median of Two Sorted Arrays |
| Stack | Valid Parentheses | Daily Temperatures | Largest Rectangle in Histogram |
| Heap, intervals | Kth Largest Element in a Stream | Merge Intervals | Merge k Sorted Lists |
| Trees | Maximum Depth of Binary Tree | Validate Binary Search Tree | Binary Tree Maximum Path Sum |
| Graphs | Flood Fill | Number of Islands | Word Ladder |
| Backtracking | (none) | Subsets | N-Queens |
| Dynamic programming | Climbing Stairs | Coin Change | Edit Distance |

These are the names of the problems on LeetCode.

More in this handbook: [problems and solutions](standardized_coding_test/README.md) · [the algorithms notebook](../dsa/python_algorithms_notebook.md) · [a worked test](standardized_coding_test/sample_test_walkthrough.md)

---

## 14. Check before you finish

- Does it work for an empty input, one item, all equal, and negative numbers?
- Is every `while` loop closer to its end after each round?
- Did you change a list or dictionary while looping over it?
- Did you store `chosen`, or a copy of it?
- Can you say time **and** memory in one sentence?

---

Docs: [bisect](https://docs.python.org/3/library/bisect.html) · [heapq](https://docs.python.org/3/library/heapq.html) · [time complexity of Python's own types](https://wiki.python.org/moin/TimeComplexity)

Next: [Interview questions](python_interview_questions.md) · Back to [Start here](START_HERE.md)
