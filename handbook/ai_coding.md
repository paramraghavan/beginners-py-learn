# AI Coding: New Code and Maintenance

Get good code from an AI assistant, at a low cost, that your team can still maintain next year.

**The whole idea:**

1. **You** decide the design.
2. The AI drafts example inputs and outputs. **You check them.**
3. The AI writes the tests and the code, in small steps.
4. **You** review it, and merge only what you can explain.

**Go to:** [New code](#3-new-code) · [Maintain code](#4-maintain-code) · [Cost](#5-keep-the-cost-low) · [Testing](#6-test-and-review) · [Performance](#7-performance) · [Prompts to copy](#8-prompts-to-copy)

New to programming? Start with [learning to code with AI](../quick101/coding_with_ai.md).

---

## 1. Golden rules

1. **Design first, code second.**
2. **Agree on examples before code.**
3. **A person checks the expected outputs.** [Why?](#why-a-person-checks-the-expected-outputs)
4. **One small change at a time.** You can review it in about 15 minutes.
5. **Never change a test to make the code pass.**
6. **Never merge code you can't explain.**
7. **Give the AI the right files, not all the files.**
8. **After two failed fixes, stop.** [Why?](#after-two-failed-fixes-stop)
9. **Measure before you make it faster.** [Why?](#7-performance)
10. **No passwords, keys or private data in a prompt.** Use only tools your company allows.

---

## 2. The method: design, examples, code

| Step | You | The AI | Stop when |
|---|---|---|---|
| **1. Think** | Say the problem, the limits, and what is out of scope | Asks questions. Offers 2 or 3 designs, with the weak points of each | You chose one, and can say why |
| **2. Examples** | **Check every expected output yourself** | Drafts a table of inputs and outputs, with the difficult cases | You agree with every row |
| **3. Tests** | Read them. They must match the table | Turns the table into tests | They fail, because there is no code yet |
| **4. Code** | Watch the size of the change | Writes the smallest code that passes | All tests pass |
| **5. Review** | Read the change line by line | A **new chat** looks for mistakes | You can explain it |
| **6. Keep** | Commit the design note, tests and code together | Drafts the note and the commit message | It's merged |

Steps 1 and 2 are where you add the most value. They're also cheap: a mistake in the design is one sentence to fix. In finished code, it's a rewrite.

**How much of this do I need?**

| The change | Do |
|---|---|
| Rename, small fix, one-time script | Ask, read it, run it |
| New function, new rule, a bug | Steps 2 to 5 |
| New pipeline, new service, many files | All steps, split into small changes |
| Payments, security, deleting data | All steps, and a second person reviews |

### Why a person checks the expected outputs

A test compares what the code gives with what you **expect**. If the AI misunderstands your rule, it makes the same mistake in both. They match, the test passes, and the result is still wrong. The AI is marking its own homework.

The rule: **"Orders of 100 or more get 10% off."** The AI reads it as "more than 100", and writes both parts:

```python
def price(total):
    return total * 0.9 if total > 100 else total


assert price(200) == 180
assert price(100) == 100          # wrong, but the test passes
print("tests pass")
```

Output:

```text
tests pass
```

A customer who spends exactly 100 pays 100, not 90. The test now **protects the bug**: when someone fixes the code, the test fails.

Ask for the examples first, and the mistake is easy to see:

| Order total | The AI expects | Your check, from the rule |
|---|---|---|
| 99 | 99 | Correct |
| **100** | **100** | **Wrong.** "100 or more" includes 100, so it's 90 |
| 200 | 180 | Correct |

**How to check well**

1. **Use the rule, not the code.** Work it out by hand, in a spreadsheet, or from a report you already trust.
2. **Use small numbers.** Three rows you can add up in your head are better than 10,000 that you can't.
3. **Look hardest at the edges:** exactly at the limit, empty, repeated, missing, wrong order.
4. **You can't decide what is right?** Then the rule isn't clear. Ask the person who owns it, not the AI.
5. **Then lock it.** The AI may change the code, but not the expected results.

For a data pipeline, take 5 to 10 real cases, remove the private data, and work out the correct output by hand. Compare totals with a source you trust, such as last month's finance report.

A second AI chat can look for mistakes too. It helps, but it can misread an unclear rule in the same way, so it doesn't replace your check.

**In short:** the AI can write the questions. You decide the answers.

---

## 3. New code

Example: order updates arrive every day. Clean them before they go into a table.

**Step 1, the design,** is a short note. Save it next to the code:

```text
Goal:         one clean row for each order
Input:        a list of rows: order_id, amount (text), updated_at (ISO date)
Rules:        same order twice: keep the newest updated_at
              amount is missing: put the row in "rejected". Never use 0
Money:        Decimal, not float
Out of scope: currencies, writing to the database
```

**Step 2, the examples.** Ask the AI for a draft. Then check each row against the rules, not against any code:

| # | Case | Input (id, amount, updated) | Expected good | Expected rejected |
|---|---|---|---|---|
| 1 | Normal | A 10.50 on day 1 | A 10.50 | none |
| 2 | Same order, newest last | A 10 on day 1, A 12 on day 2 | A 12 | none |
| 3 | Same order, **newest first** | A 12 on day 2, A 10 on day 1 | A 12 | none |
| 4 | Missing amount | A with no amount on day 1 | none | A |
| 5 | Nothing arrived | no rows | none | none |

Row 3 is the kind of row a person adds. You know that files can arrive in the wrong order. The AI doesn't, until you say so.

**Step 3, the tests.** `test_orders.py` is the same table, as code:

```python
from decimal import Decimal

import pytest

from orders import clean


def row(order_id, amount, day):
    return {"order_id": order_id, "amount": amount, "updated_at": f"2026-03-0{day}"}


@pytest.mark.parametrize(
    "rows, good, rejected",
    [
        pytest.param([row("A", "10.50", 1)], {"A": "10.50"}, [], id="normal"),
        pytest.param([row("A", "10", 1), row("A", "12", 2)], {"A": "12"}, [], id="newest_last"),
        pytest.param([row("A", "12", 2), row("A", "10", 1)], {"A": "12"}, [], id="newest_first"),
        pytest.param([row("A", "", 1)], {}, ["A"], id="missing_amount"),
        pytest.param([], {}, [], id="no_rows"),
    ],
)
def test_clean(rows, good, rejected):
    result, bad = clean(rows)
    assert result == {key: Decimal(value) for key, value in good.items()}
    assert [r["order_id"] for r in bad] == rejected
```

**Step 4, the code.** This first draft, `orders.py`, looks fine:

```python
from decimal import Decimal


def clean(rows):
    """Return ({order_id: amount}, rejected rows)."""
    good, rejected = {}, []
    for row in rows:
        if not row["amount"]:
            rejected.append(row)
            continue
        good[row["order_id"]] = Decimal(row["amount"])
    return good, rejected
```

```bash
python -m pytest -q
```

Output (shortened):

```text
FAILED test_orders.py::test_clean[newest_first]
1 failed, 4 passed in 0.00s
```

It keeps the **last** row, not the **newest** one. That's easy to miss in a quick review. The example found it.

Tell the AI which example fails, and the rule behind it. Don't say only "fix it". The corrected `orders.py`:

```python
from decimal import Decimal


def clean(rows):
    """Return ({order_id: amount}, rejected rows). The newest update wins."""
    good, rejected = {}, []
    for row in sorted(rows, key=lambda r: r["updated_at"]):
        if not row["amount"]:
            rejected.append(row)
            continue
        good[row["order_id"]] = Decimal(row["amount"])
    return good, rejected
```

```bash
python -m pytest -q
```

Output:

```text
.....                                                                    [100%]
5 passed in 0.00s
```

**Step 5, the review,** often finds a question nobody asked. Here: what if the *newest* row has no amount? This code keeps the older amount, and rejects the new row. Is that right? Decide, then add row 6 to the table.

---

## 4. Maintain code

With existing code, the risk is different: **it already works, and someone depends on it.** So first record what it does today. Then change it.

| Step | Do |
|---|---|
| 1. **Understand** | Ask: "Explain what this does. Which files call it? What could break?" Check two or three of the answers yourself |
| 2. **Record** | Save today's outputs for real cases, before any change |
| 3. **Decide** | Write what should change, and **what must stay the same** |
| 4. **Change** | The smallest change that does it. No tidying in the same commit |
| 5. **Compare** | Run old and new on the same input. Every difference must be one you wanted |

Example: the AI rewrote a function to make it "cleaner". Compare old and new before you trust it:

```python
def old_shipping(total):
    if total > 50:
        return 0
    if total > 20:
        return 3
    return 5


def new_shipping(total):          # the AI's version
    return 0 if total >= 50 else 3 if total > 20 else 5


differences = [
    (total, old_shipping(total), new_shipping(total))
    for total in range(101)
    if old_shipping(total) != new_shipping(total)
]
print("checked:", 101, "different:", len(differences))
for total, old, new in differences:
    print(f"total {total}: was {old}, now {new}")
```

Output:

```text
checked: 101 different: 1
total 50: was 3, now 0
```

`>` became `>=`. One customer in this range now pays less. Maybe that's right, but a person should decide it.

**For a data pipeline,** write the new result to a separate table, and compare it with the old one:

| Compare | It finds |
|---|---|
| Number of rows | Lost or repeated rows |
| Keys that appear more than once | A join that multiplies rows |
| Sum of each money or count column | Wrong amounts |
| Number of empty values in each column | A broken join or conversion |
| Rows in one table but not in the other, both ways | Everything else |

**Fix a bug** in this order: write a test that fails because of the bug, fix the bug, see the test pass. Keep the test, so the bug can't come back.

**Watch out**

- **Don't mix a fix with a cleanup.** A reviewer can't see which line matters. Make two commits.
- **"This code is not used" needs proof.** A scheduled job, another repository or a report may use it. Search first.
- **Strange code often has a reason.** Read the commit history before you remove it.

### Make the project easy for AI, and for people

Put a short instructions file in the repository. Many tools read `AGENTS.md`, and some use their own name, such as `CODEX.md` or `CLAUDE.md`. Check which one your tool reads.

```text
# Project notes
Run tests:   python -m pytest -q
Check style: ruff check .
Layout:      src/jobs = one file for each pipeline, src/common = shared code
Rules:       money is Decimal. Times are UTC. No SELECT *
Never:       change a file in migrations/. Edit a test to make it pass
Done means:  tests pass, style check passes, and the change is explained in the commit
```

Keep it under a page. The tool may read it in every chat, so each extra line costs money every time. Add a line when the AI makes the same mistake twice.

---

## 5. Keep the cost low

You pay for text the AI reads and writes, measured in **tokens** (pieces of words). In most tools, each new message sends the earlier conversation again. Long chats therefore cost more with every message, even where the repeated part has a lower price.

| Money goes to | Do this instead |
|---|---|
| One endless chat | One task, one chat. Start new when the topic changes |
| "Look at the whole repository" | Name the files and the function |
| A vague request, then five corrections | Spend two minutes on the goal, the rules and the examples |
| The strongest model for everything | Strong model: design, difficult bugs, review. Cheaper model: tests from a table, renames, documentation |
| Long logs pasted in full | The error, and the 20 lines around it |
| Trying the same fix again and again | Rule 8: stop after two |
| Many AI agents at the same time | One, unless the tasks are really separate |
| Asking the AI to process every row of data | Ask it to **write a program** that processes the rows. You pay once, and get the same result every time |

The last row is often the largest saving in data work.

### After two failed fixes, stop

The AI fixes a bug. It still fails. It tries again. It still fails. **Don't ask a third time in the same chat.** Two misses usually mean that the AI has the wrong idea of the problem, or is missing a fact. Another try doesn't change that.

**What happens if you continue**

- **It builds on its own mistake.** The wrong idea stays in the chat, and the next answer starts from it.
- **The code gets worse.** Each try leaves something behind: an extra `if`, a `try/except`, a changed test.
- **You pay more for each try,** because the long chat is sent again.

**Example:** a daily total is too high.

| Try | The AI's fix | Result |
|---|---|---|
| 1 | Remove repeated rows at the end | Still too high |
| 2 | Round the amounts | Still too high |
| **Stop** | You look at one order, step by step. It is one row before the join, and two rows after it | **The cause: a customer has two addresses, so the join repeats the order** |
| New chat | "The join repeats an order when a customer has two addresses. Use only the current address." | Fixed |

The AI was repairing the total. The problem was in the join, and nobody had told it.

**What to do**

1. **Undo both tries.** Go back to the last version that worked, with Git.
2. **Find one fact yourself.** Take the smallest input that fails, and look at the data after each step. Where is it wrong for the first time?
3. **Start a new chat** with only what matters:

```text
Problem:   <what happens, and what should happen>
Example:   <the smallest input that fails, and the correct output>
I checked: <where the data is still right, and where it is wrong>
Tried:     <fix 1> and <fix 2>. Neither worked, because <...>
First explain the cause, and how to prove it. Don't change code yet.
```

4. **Still stuck?** Try a stronger model once, or ask a colleague. Maybe the design is wrong, not the code.

Two is a guide, not a law. If the second try fails with a **new** error that brings you closer, that's progress. If the **same** problem is still there, stop.

### Measure the right thing

The AI bill is only one part. Count the cost of a *finished* change:

```text
AI cost + your time to write, review and fix + bugs found later
```

Cheap code that takes a day to review isn't cheap. To see if AI helps your team, compare a few weeks before and after: time from start to merged, bugs found after release, and changes that had to be undone. Don't count lines of code. AI makes more lines very easily.

---

## 6. Test and review

**Who does what**

| Good work for AI | Keep for a person |
|---|---|
| Suggest difficult cases: empty, repeated, very large, wrong order | Decide the correct output |
| Turn a table of examples into tests | Check that each test can fail |
| Look for mistakes in a new chat | Approve the change |

**Check that a test works:** break the code on purpose. If the test still passes, it checks nothing.

**What to look for in AI code**

| Look for | Why |
|---|---|
| `except Exception: pass`, or a default instead of an error | It hides problems, so wrong data looks right |
| A library you don't know | Check that it exists, is maintained, and has a license you can use. AI can invent names, and attackers publish packages under them |
| Changed or removed tests | See rule 5 |
| More than you asked for | Extra options and layers that somebody must maintain. Ask for less |
| A second copy of something you already have | Point to the existing function |
| Text joined into SQL | Use parameters. See [Security](security-best-practices.md) |
| Old ways to call a library | Compare with the documentation for *your* version |

---

## 7. Performance

**Find out what is slow before you change anything. Afterwards, check that the change really helped.**

If you only say "optimize this", the AI sees your code, but not where the time goes. So it guesses: add a cache, use threads, rewrite the loop. The result can be longer, no faster, and slightly wrong. The word "optimized" proves nothing. Two time measurements do.

### Example: measure first

This program removes blocked customers from 20,000 orders, and adds up the prices. Time each part:

```python
from time import perf_counter

blocked = [f"c{n}" for n in range(0, 40_000, 2)]
orders = [(f"c{n}", "10.50") for n in range(20_000)]


def remove_blocked(orders, blocked):
    return [order for order in orders if order[0] not in blocked]


start = perf_counter()
kept = remove_blocked(orders, blocked)
print(f"remove blocked: {perf_counter() - start:.4f} s")

start = perf_counter()
total = sum(float(price) for _, price in kept)
print(f"add up prices:  {perf_counter() - start:.4f} s")

# One change: look up in a set, not in a list
start = perf_counter()
faster = remove_blocked(orders, set(blocked))
print(f"with a set:     {perf_counter() - start:.4f} s")
print("same result:", faster == kept)
```

Output (your times will differ):

```text
remove blocked: 1.3393 s
add up prices:  0.0004 s
with a set:     0.0013 s
same result: True
```

- **Without measuring,** the AI may add a cache to the price conversion. That part takes almost no time, so the program is just as slow, and you have a cache to maintain.
- **After measuring,** you change one word in the slow part. It's hundreds of times faster, and the last line proves that the result is the same.

### Steps

1. **Set a target:** "This job must finish in 5 minutes." Already fast enough? Stop here.
2. **Measure** each part, with realistic data. See [Performance](python_performance.md).
3. **Give the AI the numbers,** not only the code.
4. **Ask for one change,** and what it costs in memory and in readability.
5. **Measure again.** Then compare old and new outputs, as in [section 4](#4-maintain-code). Fast and wrong is worse than slow.
6. **Not clearly faster? Undo it.**

If the AI can't run your code, ask it for the commands, and measure yourself. "This should be 10 times faster" isn't proof. The prompt is in [section 8](#8-prompts-to-copy).

In data work, the slow part is often reading too much data, or one bad join, not the Python code. Look at the query plan or the Spark UI before you ask for a rewrite.

| In data work, ask first about | Because |
|---|---|
| Reading less: only the columns and dates you need | It's usually the largest gain, and cloud databases often charge by data read |
| Loading only new rows | Yesterday's data didn't change |
| Python loops over rows | pandas, SQL or Spark can do it in one step |
| Many small files | Opening each one takes time |

---

## 8. Prompts to copy

Replace the parts in `< >`.

**Design**

```text
I want to <goal>. Input: <...>. Output: <...>. Limits: <size, time, tools>.
Out of scope: <...>.
Don't write code yet. First ask me what is unclear. Then give me 2 or 3
designs, the weak points of each, and the one you would choose.
```

**Examples**

```text
Here is the design: <...>.
Make a table of 8 to 12 examples: case, input, expected output, and the rule
that gives this output. Include empty, repeated, missing, wrong order and
limit values. Mark every row where the design doesn't give a clear answer.
Don't write code.
```

**Build**

```text
I checked these examples: <table>. Turn them into tests in <file>, and run
them. They should fail. Then write the smallest code that passes.
Don't change the tests. Don't add features or libraries. If a test looks
wrong, stop and tell me.
```

**Change existing code**

```text
In <file>, <function> should <new behavior>. This must stay the same: <...>.
First tell me who calls it and what could break. Then make the smallest
change, and list every difference in behavior.
```

**Make it faster**

```text
This job takes <40 minutes>. <35> of them are in <this join>. The target is
<10 minutes>. Here is the measurement: <...>.
Suggest one change, and what it costs in memory and readability. Show the time
before and after on the same data, and check that the output is the same.
```

**Review, in a new chat**

```text
Review this change. The goal was: <...>.
Look for wrong results, hidden errors, missing cases, security problems and
code we don't need. For each one: the line, an input that shows the problem,
and how serious it is. If you find nothing, say so. Don't write new code.
```

---

## 9. Check before you finish

- [ ] The goal and the rules are written down, in the repository.
- [ ] A person checked every expected output.
- [ ] No test was changed to make the code pass.
- [ ] For a change: old and new were compared, and every difference is wanted.
- [ ] Any new library is real, needed and allowed.
- [ ] No passwords, keys or private data went into a prompt or the code.
- [ ] I can explain every line to a colleague.

---

## 10. Practice

**1.** The rule is: "Delivery is free for members, and for orders over 50." The AI drafts these examples. Which expected result is wrong, and which case is missing?

| Member | Order total | Expected delivery |
|---|---|---|
| Yes | 20 | Free |
| No | 60 | Free |
| No | 50 | Free |

<details>
<summary>Answer</summary>

The third row. "Over 50" doesn't include 50, so this customer pays. If you aren't sure that the rule means this, ask its owner. The missing case is the normal one: not a member, and a small order, such as 20. That customer pays too.

</details>

**2.** You ask for a one-line bug fix. The AI returns a change in 14 files, "with some improvements". What do you do?

<details>
<summary>Answer</summary>

Don't review it. Ask again for the smallest change that fixes the bug, and nothing else. If an improvement is worth it, make it a separate change, with its own tests.

</details>

**3.** You need to put 2 million product names into 12 categories. Do you send each name to an AI?

<details>
<summary>Answer</summary>

Not first. Many names repeat, so take the unique ones. Ask the AI to help you write rules for the clear cases, and test them on examples you labeled yourself. Then send only the unclear names to a small, cheap model, and save each answer so that you never pay for it twice.

</details>

**Small project:** choose one small change you must make this week. Write five examples before you open the AI tool. Note the time and cost, and compare with your last similar change.

---

## 11. Explain it aloud

<details>
<summary>How do you use AI in your work and stay in control?</summary>

I decide the design and the expected outputs. The AI drafts examples, tests and code in small steps. I compare the results with outputs I checked myself, and I merge only what I can explain.

</details>

<details>
<summary>Why shouldn't the same AI write the code and decide the expected results?</summary>

Because it can make the same mistake twice. If it misunderstands the rule, the code and the test are both wrong in the same way, and the test passes. The expected result has to come from the rule, checked by a person.

</details>

<details>
<summary>How do you change old code that has no tests?</summary>

I record what it does now, with real inputs. Those outputs become the first tests. Then I make one small change, run old and new on the same data, and check that every difference is one I wanted.

</details>

---

Docs: [AGENTS.md](https://agents.md/) · [Claude Code: best practices](https://code.claude.com/docs/en/best-practices) and [managing costs](https://code.claude.com/docs/en/costs) · [GitHub Copilot: best practices](https://docs.github.com/en/copilot/get-started/best-practices) · [OWASP: risks of AI applications](https://owasp.org/www-project-top-10-for-large-language-model-applications/)

Related: [Testing](python_testing.md) · [Errors and debugging](python_errors_debugging.md) · [Performance](python_performance.md) · Back to [Start here](START_HERE.md)
