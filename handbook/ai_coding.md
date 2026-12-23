# Using AI to write and maintain code

**The AI writes the code. You tell it what is right, and check that it did it.**

| Step | You type | The AI answers | You check |
|---|---|---|---|
| **1. Describe** | The goal, the rules, and one or two examples | Questions, and a table of inputs and expected outputs | |
| **2. Examples** | What is wrong in the table | The corrected table | **Every expected output** |
| **3. Build** | "The table is correct. Build it" | The tests and the code | The tests pass |
| **4. Review** | "Explain this change" | An explanation, and fixes for what you found | You can explain it too |

**Something is wrong? Go back to the step where it started:**

- The rule was unclear: step 1.
- An expected output was wrong: step 2.
- The examples are right, but the code is wrong: step 3.

**Go to:** [New code](#new-code) · [Larger job](#larger-job-design-first-then-small-steps) · [Change existing code](#change-existing-code) · [Fix a bug](#fix-a-bug) · [Make it faster](#make-it-faster) · [Cost](#keep-the-cost-low) · [Checklist](#check-before-you-merge)

New to programming? Start with [learning to code with AI](../quick101/coding_with_ai.md).

## Golden rules

1. **Agree on the design and examples before any code.** Changing a sentence is cheap. Changing code is expensive.
2. **You check the expected outputs.** A test only proves that the code matches the expected output. If that is wrong, the test passes and the code is wrong too. [Example](#why-you-check-and-not-the-ai).
3. **Never change a test just to make the code pass.** A failed test is a smoke alarm. Look for the fire.
4. **One small change at a time.** When something breaks, you know what did it.
5. **After two failed fixes, stop.** The AI is missing a fact. [Find it](#two-failed-fixes-stop).
6. **Measure before you make it faster.** Otherwise the AI guesses what is slow.
7. **Never merge code you can't explain.** When it fails at night, you have to fix it.
8. **No passwords or private data in a prompt.** Use made-up data and approved tools.

---

## New code

Example: a shop gives a discount on large orders. You want a function that works out the price to pay.

Steps 1 to 3 are one chat. On this page, **You type** is your message to the AI, **The AI answers** is what comes back, and **You check** is your own work, away from the chat.

### Step 1. You describe what you want

**You type:**

```text
I need a Python function price_to_pay(total).
Rule:    orders of 100 or more get 10% off.
Example: an order of 200 costs 180.

Don't write code yet. Ask me about anything unclear. Then make a table of
examples, with the order total and the price you expect. Include unusual ones.
```

That's all you need: **what** you want, **the rule**, and **one example**.

**The AI answers** with a table of examples. If it asks questions first, answer them, and it makes the table after that.

### Step 2. You check the examples

**You check** each row against **your rule**. The first two columns are the AI's answer. The last one is yours:

| Order total | The AI expects | Your check |
|---|---|---|
| 50 | 50 | Correct. No discount |
| 99 | 99 | Correct. Just under 100 |
| 100 | **100** | **Wrong.** The rule says "100 or more", so it's 90 |
| 200 | 180 | Correct |
| 0 | 0 | Correct |
| -5 | **Not clear** | **You decide:** it's an error |

This is your most important work. You found one mistake and one missing rule before any code exists. If you don't know an answer, ask the person who owns the rule.

**You type** only what is wrong or not clear:

```text
Two corrections:
- 100 costs 90. The rule is "100 or more", not "more than 100".
- A negative total is an error. Raise a ValueError.
The other rows are correct. Show me the corrected table. Don't write code yet.
```

**The AI answers** with the corrected table. **You check** it once more. All correct? Go to step 3.

#### Why you check, and not the AI

What if nobody checks the row for 100? The AI uses its wrong idea twice, in the code and in the test:

```python
def price_to_pay(total):
    return total * 0.9 if total > 100 else total    # wrong: should be >=


assert price_to_pay(100) == 100                     # wrong: should be 90
print("test passed")
```

It prints `test passed`, because the two mistakes agree. But the customer pays 100, not 90. Only someone who goes back to the **rule** can see it.

### Step 3. The AI builds it

**You type:**

```text
The table is correct. Now write one test for each row in test_prices.py, and
run them. They should fail, because there is no code yet. Then write the
smallest code in prices.py that passes. Don't change the expected results.
If one looks wrong, stop and tell me.
```

**The AI** works in this order:

1. It writes `test_prices.py`.
2. It runs the tests. They **fail**, because `prices.py` doesn't exist yet.
3. It creates `prices.py`.
4. It runs the tests again. Now they **pass**.

**Why fail first?** It shows that the tests really check something. A test that can't fail is useless.

**The AI answers** with two files. Open them to see the result:

<details>
<summary>test_prices.py: your table, as code</summary>

```python
import unittest

from prices import price_to_pay


class TestPriceToPay(unittest.TestCase):
    def test_no_discount_below_100(self):
        self.assertEqual(price_to_pay(0), 0)
        self.assertEqual(price_to_pay(50), 50)
        self.assertEqual(price_to_pay(99), 99)

    def test_discount_from_100(self):
        self.assertEqual(price_to_pay(100), 90)
        self.assertEqual(price_to_pay(200), 180)

    def test_negative_total_is_an_error(self):
        with self.assertRaises(ValueError):
            price_to_pay(-5)
```

</details>

<details>
<summary>prices.py: the code</summary>

```python
def price_to_pay(total):
    """Orders of 100 or more get 10% off."""
    if total < 0:
        raise ValueError("total can't be negative")
    if total >= 100:
        return total * 0.9
    return total
```

For real money, use `Decimal`, so that cents are exact.

</details>

**You check** that the tests failed first, and pass now. If your AI tool is only a chat, it can't run code. Save the two files, and run `python -m unittest test_prices` yourself.

### Step 4. You review it

**You check the tests first.** They must match your table: 100 gives 90, and so on. Watch for changed numbers, deleted tests and `skip`. An expected result changes only when *you* decide that the rule or the test was wrong.

**Then you read the code.** Is there anything you can't explain?

**You type:**

```text
Explain this change step by step, using this input: <example>.
Show the data after each step. For each line that isn't obvious, say what
would go wrong without it.
```

**The AI answers** with an explanation. **You check** that it makes sense.

This finds problems that tests miss. For example, in a report, the AI fixes repeated orders with `drop_duplicates`, and the tests pass. Ask "Why do they repeat?" The real cause may be a wrong join, and the line only hides it. Still too complex? Ask for the simplest version that passes the same tests.

**Then get a second look,** in a new chat. It can't see the first one, so give it your rules and the code.

**You type:**

```text
Review this change. The rules are: <rules>.
For each problem, give the line, an input that shows it, and the correct result.
Don't edit anything.
```

**The AI answers** with a list of problems. **You check** each one against your rules, because some may not be real. Ask the first chat to fix the real ones.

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

Example: the same shop wants a sales report every evening.

### 1. Ask for designs

**You type:**

```text
I need a daily sales report for a small shop.
Input:  a CSV file with the orders of the day.
Output: the number of orders, and the total after discount.
One person reads it, once a day.

Don't write code yet. Ask me what is unclear. Then give me 2 simple designs,
with the good and weak points of each, and say which one you would choose.
```

**The AI answers** with its questions, and then the designs. For example:

| Design | Good | Weak |
|---|---|---|
| **A.** A script that writes a small report file | Quick to build, easy to maintain | You open a new file each day |
| **B.** A web page that shows the numbers | Always up to date, many people can see it | Much more to build and look after |

**You check** which one fits. One person reads it once a day, so A is enough.

### 2. Choose one, and split it

**You type:**

```text
Use design A. Describe it in a few sentences, and say what is not included.
Then split it into small steps. Each step must work and be tested on its own.
List them, and wait for me.
```

**The AI answers** with a short design, and the steps:

1. Read the orders from the file.
2. Work out the price of each order, with `price_to_pay`.
3. Add them up, and write the report.

**You check** that you can explain the design, and that each step is small: you can say what it does in one sentence, and review it in about 15 minutes.

### 3. Build one step at a time

**You type:**

```text
Do step 1 only. Don't change anything else. If you see other problems, list
them, but don't fix them.
```

**The AI answers** with the change for that step. **You check** it as in [New code](#new-code), and commit. Then ask for step 2.

---

## Change existing code

It already works, and someone depends on it. So first find out what it does today.

Example: the shop now gives the 10% discount from **50**, not from 100.

### 1. Record what it does today

**You type:**

```text
In prices.py, price_to_pay gives 10% off orders of 100 or more.
New rule:  10% off orders of 50 or more.
Example:   an order of 80 costs 72.
Keep:      everything else stays the same.

Don't change the code yet. First tell me who uses this function, and what
could break. Then show what it returns today for 20.75, 50, 80, 200 and -5.
```

**The AI answers** with a list of the code that uses the function, and today's results. **You check** that nothing in the list surprises you.

### 2. Make the change, and compare

**You type:**

```text
Update the tests to the new rule first. Then make the smallest change that
passes. No cleanup. Run old and new with the same totals, and show me every
difference.
```

**The AI answers** with the change, and a comparison.

### 3. Check each difference

**You check:** did I ask for this?

| Order total | Old price | New price | Did you ask for it? |
|---|---|---|---|
| 20.75 | 20.75 | **21** | **No.** The AI also started to round prices |
| 50 | 50 | 45 | Yes |
| 80 | 80 | 72 | Yes |
| 200 | 180 | 180 | No change. Correct |
| -5 | Error | Error | No change. Correct |

**You type:**

```text
I didn't ask you to round prices. Undo that part and keep the rest.
Then compare old and new again.
```

### For a data pipeline

Ask the AI to write the new result to a separate test table, and to compare it with the old one. **You check:**

| Compare | It finds |
|---|---|
| Number of rows, and of different IDs | Lost or repeated rows |
| IDs in only one of the tables, both ways | Missing or unexpected rows, even when the counts match |
| Amounts for each ID, and totals for each day | Wrong amounts |
| Empty values and rejected rows | Failed joins or conversions |
| The same batch, run twice | Data written twice |

---

## Fix a bug

Example: the discount now starts at 50. But a customer with an order of exactly 50 paid 50, not 45.

### 1. Find the cause

**You type:**

```text
price_to_pay(50) returns 50. I expect 45, because orders of 50 or more get
10% off.
First write a test that fails because of this bug. Then explain the cause.
Don't fix it until I agree.
```

**The AI answers** with a failing test, and the cause: "The code says `total > 50`. It should say `total >= 50`."

**You check** two things. Does the test expect 45? Does the cause explain the bug? Yes: 50 is not more than 50, so there was no discount.

### 2. Fix it

**You type:**

```text
I agree. Make the smallest fix. Don't change the test. Then run all the tests.
```

**The AI answers** with the fix, and the test results. Keep the new test, so that the bug can't come back.

### Two failed fixes? Stop

The AI is missing a fact, and a third try is only another guess. **Undo both tries,** and find the fact yourself.

Example: the sales report is too high. The AI tried two fixes, and it's still too high.

**You check** one order, step by step. Order 7 is 40:

| Step | Order 7 is there | Total for order 7 |
|---|---|---|
| In the file `orders.csv` | Once | 40 |
| After the report reads the folder | **Twice** | **80** |

Now you see it: the folder also has a backup, `orders_copy.csv`, and the report reads both files. Start a **new chat** with that fact.

**You type:**

```text
The report counts every order twice. It reads all CSV files in the folder,
and the folder also has a backup, orders_copy.csv.
It should read only orders.csv.
Explain how you would fix it. Don't change the code yet.
```

**The AI answers** with a fix for the real cause. **You check** it, and say "I agree", as in step 2.

---

## Make it faster

Example: the sales report now shows customer names, and it became slow. It takes 28 seconds for 5,000 orders.

### 1. Find the slow part

**You check** [how long each part takes](python_performance.md), or ask the AI to measure it:

| Part | Time |
|---|---|
| Read the orders | Less than 0.1 seconds |
| **Find the customer names** | **28 seconds** |
| Add up the prices | Less than 0.1 seconds |

Only one part is slow. Making the others faster would change nothing.

### 2. Ask for one change

**You type:**

```text
The sales report takes 28 seconds, and almost all of it is finding the
customer names. I want it to take less than 5 seconds.
Suggest one change, and explain it. Then show the time before and after with
the same files, and check that the report is the same.
```

**The AI answers:** "The code opens the customer file again for every order. Read it once, and keep the names in a dictionary." It also shows the new time: less than 0.1 seconds.

### 3. Check the result

**You check** two things:

- **Is it really faster?** Look for measured times, not "this should be faster". If the AI can't run the code, measure it yourself.
- **Is the report the same?** Fast and wrong is worse than slow.

Not clearly faster? Undo it. Fast enough? Stop.

**For a data pipeline,** first ask: can we read less data, or only the new rows?

---

## Keep the cost low

Many AI tools charge for how much the AI **reads** and **writes**. So give it less to read, and avoid doing the work twice.

1. **Start a new chat for each task.** In a long chat, the AI usually reads all the old messages again each time.
2. **Name the file.** "Look in `prices.py`" costs less than "look in my project".
3. **Check the examples before the code.** A wrong row is cheap to correct. Wrong code has to be written again.
4. **Use a cheaper model for easy work,** such as renaming. Keep the strong one for design and difficult bugs.
5. **Write your project's rules once,** in the instructions file that your tool reads. Keep it short.

### Ask for a program, not for the answer

Example: you want the total of 5,000 orders.

| You type | What happens |
|---|---|
| "Here are 5,000 orders. Add them up." | The AI reads every order, and may add them up wrong. Tomorrow you pay again |
| "Write a program that adds up the orders in `orders.csv`." | You pay once. Tomorrow you run it again, without the AI |

**Your time costs money too.** If you spend longer correcting the AI than doing the job yourself, do it yourself.

---

## Check before you merge

To **merge** is to add your change to the main project, where other people use it. **You check** these first:

- [ ] **It's right.** I checked the expected results myself, and the tests pass.
- [ ] **It's only what I asked for.** There are no extra features, files or libraries.
- [ ] **It's safe.** There are no passwords or private data in the code.
- [ ] **It fails clearly.** Bad input gives an error, not a wrong number.
- [ ] **I can explain it** to a colleague.

One box is empty? Don't merge yet.

**Does the code use a database?** Also check that values go into SQL as [parameters](security-best-practices.md#sql-injection-prevention), not as text joined into the query.

[Testing](python_testing.md) · [Debugging](python_errors_debugging.md) · [Security](security-best-practices.md) · Back to [Start here](START_HERE.md)
