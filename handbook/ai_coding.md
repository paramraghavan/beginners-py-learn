# Using AI to write and maintain code

**The AI writes the code. You tell it what is right, and check that it did it.**

| Step | You | The AI |
|---|---|---|
| **1. Describe** | Write the goal, the rules, and one or two examples | Asks about anything unclear |
| **2. Examples** | **Check every expected output** | Writes a full table of inputs and outputs |
| **3. Build** | Say "build it" | Writes the tests and the code, and runs them |
| **4. Review** | Read the change, and decide | Explains it, and fixes what you found |

**Go to:** [New code](#new-code) · [Larger job](#larger-job-design-first-then-small-steps) · [Change existing code](#change-existing-code) · [Fix a bug](#fix-a-bug) · [Make it faster](#make-it-faster) · [Cost](#keep-the-cost-low) · [Checklist](#check-before-you-merge)

New to programming? Start with [learning to code with AI](../quick101/coding_with_ai.md).

## Golden rules

1. **Agree on the design and examples before any code.** Changing a sentence is cheap. Changing code is expensive.
2. **You check the expected outputs.** If the AI writes the code *and* the answers, it can make the same mistake in both.
3. **Never change a test just to make the code pass.** A failed test is a smoke alarm. Look for the fire.
4. **One small change at a time.** When something breaks, you know what did it.
5. **After two failed fixes, stop.** The AI is missing a fact. [Find it](#two-failed-fixes-stop).
6. **Measure before you make it faster.** Otherwise the AI guesses what is slow.
7. **Never merge code you can't explain.** When it fails at night, you have to fix it.
8. **No passwords or private data in a prompt.** Use made-up data and approved tools.

---

## New code

Example: order updates arrive every day, sometimes in the wrong order. You want one clean amount for each order.

### Step 1. You describe what you want

```text
I need a Python function clean(rows).
Input:  a list of rows. Each has order_id, amount (text) and updated_at (YYYY-MM-DD).
Output: a dictionary of amounts by order_id, and a list of rejected rows.
Rules:  - The newest update of an order wins.
        - An empty amount is rejected. Never use 0 instead.
        - Amounts are Decimal.
Example: order A is 10 on March 1 and 12 on March 2. The result is A = 12.

Don't write code yet. Ask me about anything unclear. Then make a table of
examples with the input, the expected output, and the rule behind it.
Include empty, repeated, missing and wrong-order cases.
```

### Step 2. The AI writes the examples, and you check them

The AI fills in the first three columns. You do the last one, from **your rules**:

| Updates for order A, as they arrive | AI expects | Rejected | Your check |
|---|---|---|---|
| March 1: 10.50 | 10.50 | None | Correct |
| March 1: 10, then March 2: 12 | 12 | None | Correct |
| March 2: 12, then March 1: 10 | **10** | None | **Wrong.** March 2 is newer, so it's 12 |
| March 1: empty | No amount | March 1 | Correct |
| March 1: 10, then March 2: empty | **Not clear** | March 2 | **You decide:** keep 10 |
| March 1: 0 | 0 | None | Correct. Zero is a real amount |
| No updates | No amount | None | Correct |

This is your most important work. You found one mistake and one missing rule before any code exists. If you don't know an answer, ask the person who owns the rule.

### Step 3. The AI builds it

```text
Two corrections:
- Row 3 is 12. The newest date wins, not the last row.
- Row 5: keep 10, and reject the empty update.
The other rows are correct.

Now write one test for each row in test_orders.py, and run them. They should
fail, because there is no code yet. Then write the smallest code in orders.py
that passes. Don't change the expected results. If one looks wrong, stop and
tell me.
```

<details>
<summary>test_orders.py: your table, as code</summary>

```python
import unittest
from decimal import Decimal

from orders import clean


def row(day, amount, order_id="A"):
    return {"order_id": order_id, "amount": amount, "updated_at": f"2026-03-{day:02d}"}


class TestClean(unittest.TestCase):
    def test_updates(self):
        older, newer, blank = row(1, "10"), row(2, "12"), row(2, "")
        cases = [
            ([row(1, "10.50")], {"A": Decimal("10.50")}, []),
            ([older, newer], {"A": Decimal("12")}, []),
            ([newer, older], {"A": Decimal("12")}, []),
            ([row(1, "")], {}, [row(1, "")]),
            ([older, blank], {"A": Decimal("10")}, [blank]),
            ([row(1, "0")], {"A": Decimal("0")}, []),
            ([], {}, []),
        ]
        for rows, amounts, rejected in cases:
            with self.subTest(rows=rows):
                self.assertEqual(clean(rows), (amounts, rejected))

    def test_orders_are_independent(self):
        rows = [row(1, "10"), row(1, "8", "B"), row(2, "12")]
        self.assertEqual(clean(rows), ({"A": Decimal("12"), "B": Decimal("8")}, []))
```

</details>

<details>
<summary>orders.py: the code</summary>

```python
from decimal import Decimal


def clean(rows):
    """Return ({order_id: amount}, rejected rows). The newest update wins."""
    amounts, latest, rejected = {}, {}, []
    for row in rows:
        if row["amount"] == "":
            rejected.append(row)
            continue
        key, date = row["order_id"], row["updated_at"]
        if key not in latest or date > latest[key]:
            latest[key] = date
            amounts[key] = Decimal(row["amount"])
    return amounts, rejected
```

</details>

If your tool can't run code, save both files and run `python -m unittest test_orders` yourself.

### Step 4. You review it

**Look at the tests first.** They must match your table. Watch for changed numbers, deleted tests and `skip`. An expected result changes only when *you* decide that the rule or the test was wrong.

**Then read the code.** For anything you can't explain:

```text
Explain this change step by step, using this input: <example>.
Show the data after each step. For each line that isn't obvious, say what
would go wrong without it.
```

This finds problems that tests miss. Say the AI fixes repeated orders with `drop_duplicates`, and the tests pass. Ask "Why do they repeat?" The real cause may be a wrong join, and the line only hides it. Still too complex? Ask for the simplest version that passes the same tests.

**Then get a second look,** in a new chat:

```text
Review this change. The rules are: <rules>.
For each problem, give the line, an input that shows it, and the correct result.
Don't edit anything.
```

Commit the rules, the tests and the code together.

### How much of this do I need?

| The job | Do |
|---|---|
| Small rename, one-time script | Ask, read, run |
| New rule or function | The four steps, with 5 to 8 examples |
| New pipeline or service | [Design first](#larger-job-design-first-then-small-steps), then the four steps for each part |
| Payments, security, deleting data | All of it, and a second person reviews |

---

## Larger job: design first, then small steps

The examples say *what* the right answer is. The **design** says *how* it will work.

**1. Ask for designs:**

```text
I need to load daily order files into a table. About 1 million rows a day.
The job may run twice, and that must not create duplicates.
Don't write code. Ask me what is unclear. Then give me 2 simple designs, with
the weak points of each, and say which one you would choose.
```

The AI may offer: **A,** replace the whole table every day: simple, but slower as the data grows. **B,** update only the orders in today's file: less work, but it needs a unique order ID.

**2. Choose one, and split it:**

```text
Use design B. The order ID is always unique. Write it down in half a page,
with what is not included. Then split it into small steps. Each step must work
and be tested on its own. List them, and wait for me.
```

**3. Build one step at a time,** with the four steps above:

```text
Do step 1 only. Don't change anything else. If you see other problems, list
them, but don't fix them.
```

A step is small enough when you can say what it does in one sentence without "and", and review it in about 15 minutes. Commit after each one.

---

## Change existing code

It already works, and someone depends on it. So first find out what it does today.

**1. Understand and record:**

```text
In <file>, <function> should <new rule>. For <input>, I expect <output>.
This must stay the same: <behavior>.
Don't edit yet. First tell me who uses it and what could break. Then save what
it returns today for these inputs, as tests: <inputs>.
```

**2. Change and compare:**

```text
Make the smallest change. No cleanup. Then run old and new on the same inputs,
and list every difference.
```

**3. Approve each difference.** For example, `total > 50` became `total >= 50`, so an order of exactly 50 now gets free shipping. You didn't ask for that, so refuse it.

**For a data pipeline,** write the new result to a separate test table, and compare:

| Compare | It finds |
|---|---|
| Number of rows, and of different IDs | Lost or repeated rows |
| IDs in only one of the tables, both ways | Missing or unexpected rows, even when the counts match |
| Amounts for each ID, and totals for each day | Wrong amounts |
| Empty values and rejected rows | Failed joins or conversions |
| The same batch, run twice | Data written twice |

---

## Fix a bug

```text
For <input>, I get <wrong result>. I expect <correct result>, because <rule>.
First write a test that fails because of this bug. Then explain the cause.
Don't fix it until I agree.
```

Keep the test, so that the bug can't come back.

### Two failed fixes? Stop

More tries cost more, and leave extra code behind. **Undo both,** then follow one wrong record until you see where it goes wrong. Here, a $40 order counts as $80:

| Step | Rows | Sum |
|---|---:|---:|
| Read orders | 1 | $40 |
| Join customer addresses | **2** | **$80** |
| Group by day | 1 | $80 |

The customer has two addresses, so the join repeats the order. **Start a new chat** with that fact:

```text
This order is 1 row before the address join, and 2 rows after it.
The report needs one row for each order, with the address at purchase time.
Explain the cause, and how to find every order like this. Don't change code yet.
```

---

## Make it faster

[Measure](python_performance.md) first, and give the AI the numbers:

```text
This job takes 40 minutes, and 35 of them are in this join. The target is 10.
Suggest one change, and what it costs in memory and readability.
Show the time before and after on the same data, and check that the output is
the same.
```

Not clearly faster? Undo it. In data work, first ask: can we read less data, or only the new rows?

---

## Keep the cost low

| Do | Because |
|---|---|
| One task, one chat | Most tools send the whole chat again with every message |
| Name the file and the function | Reading the whole project costs more |
| Cheaper model for simple work, strong model for design and difficult bugs | Renames and documentation don't need the best model |
| Ask for a **program** that processes the data, not for the AI to process each row | You pay once, and get the same result every time |
| Keep test commands and project rules in the instructions file that your tool reads | You don't repeat them in every chat. Keep it short |

Count your own time too. Compare similar tasks with and without AI to see if it saves money.

---

## Check before you merge

- [ ] I checked the expected outputs, and nobody changed them to make the code pass.
- [ ] I saw the tests pass.
- [ ] I wanted every difference between old and new.
- [ ] There are no extra features, files or libraries.
- [ ] Errors are reported. A missing value doesn't quietly become 0.
- [ ] SQL uses parameters. There are no passwords or private data.
- [ ] I can explain it to a colleague.

[Testing](python_testing.md) · [Debugging](python_errors_debugging.md) · [Security](security-best-practices.md) · Back to [Start here](START_HERE.md)
