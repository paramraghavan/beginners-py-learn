# Learning to code with AI

**AI can write code for you. It can't understand it for you.** Use it as a tutor that explains, not as a machine that does your homework.

**The main rule: try first, then ask.** Ten minutes of trying teaches you more than a perfect answer you copied.

On this page, **You type** is your message to the AI, **The AI answers** is what comes back, and **You do** is your own work, away from the chat.

Already comfortable with Python? Go to [AI coding for new code and maintenance](../handbook/ai_coding.md).

## Why you still need to understand it

A calculator gives you an answer in a second. If you typed the wrong sum, only someone who understands the problem will notice. AI is the same.

One student was absent, so one score is empty.

**You type:** "Write code for the average score."

**The AI answers:**

```python
scores = [10, None, 20]
average = sum(score or 0 for score in scores) / len(scores)
print(average)
```

**You do:** run it. It prints `10.0`, with no error. Is that right? If absent means **zero**, yes. If absent students **don't count**, the average is **15**. The AI chose one without telling you. You notice only if you understand what `or 0` does.

| The AI can | You still need to |
|---|---|
| Write the code | Know what the right answer is |
| Explain the code | Check that the explanation is true |
| Suggest a fix | Know if it fixes the cause, or only hides it |
| Offer three ways to do it | Choose the one that fits |

**Watch out:** reading AI code feels like learning, because it all makes sense while you look at it. Writing it yourself is different, like swimming and watching someone swim.

## What to learn yourself

You don't need to memorize every function. You do need these, because without them you can't tell when the AI is wrong:

| Learn | So that you can |
|---|---|
| [Variables, `if` and loops](../handbook/python_basics.md) | Follow the code line by line |
| [Lists, dictionaries, sets and tuples](../handbook/python_collections.md) | Choose the right place for your data |
| [Functions](../handbook/python_functions.md) | Split a program into small parts that each do one job |
| [Errors and debugging](../handbook/python_errors_debugging.md) | Find out what went wrong |
| [Testing](../handbook/python_testing.md) | Prove that the code works |

## How to learn with it

| Step | You do | You type | The AI answers |
|---|---|---|---|
| **1. Try** | Write it yourself first, even if it doesn't work | | |
| **2. Ask** | | Your code, and "Give me one hint" | A hint, not the full code |
| **3. Predict** | Say what the code will print. Then run it | | |
| **4. Break it** | Try empty, wrong and unusual input | "Why does it fail with an empty list?" | The reason |
| **5. Repeat** | Close the chat, and write it again from memory | | |

If you can't do step 5, you haven't learned it yet. Most of the work is in the "You do" column, and that's where you learn.

## Prompts to copy

### You're stuck

**You type:**

```text
I'm learning Python. I want to <goal>. Here is my code: <code>.
Give me one hint. Don't give me the answer.
```

**The AI answers** with a hint. **You do:** try again with it. Still stuck? Ask for one more hint.

### You get an error

**You type:**

```text
I ran this code: <code>.
I expected <result>, but I got this full error: <error>.
Explain what the error means, and which line to look at. Don't fix it yet.
```

**The AI answers** with the meaning, and a line. **You do:** fix that line yourself, and run it again.

### You don't understand some code

**You type:**

```text
Explain this code line by line, for a beginner: <code>.
Use the input <example>, and show the value of each variable after each line.
```

**The AI answers** with each line and its values. **You do:** add a few `print()` lines, and check that the values are right.

### You want practice

**You type:**

```text
I just learned <topic>. Give me 3 small exercises, from easy to hard.
Don't show the answers. Check my answer when I send it.
```

**The AI answers** with three exercises. **You do:** solve one, run it, and send your code. It tells you what to improve.

### Ask better questions

| Weak question | Better, because it gives the AI something to work with |
|---|---|
| "Fix my code." | Your code, the full error, and what you expected |
| "Make me a web app." | One small part: "Read a list of expenses, and add them up" |
| "How do I use dictionaries?" | "When is a dictionary better than a list? Show one short example" |

## Example: find the AI's mistake

**You type:** "Write a function that adds up my expenses for one category."

**The AI answers:**

```python
def total_for(expenses, category):
    return sum(e["amount"] for e in expenses if e["category"] == category)


expenses = [
    {"category": "food", "amount": 12.5},
    {"category": "Food", "amount": 4.0},
    {"category": "travel", "amount": 30.0},
]
print(total_for(expenses, "food"))
```

**You do:** work out what it should print. Then run it.

<details>
<summary>What happens, and how to fix it</summary>

It prints `12.5`, but you spent `16.5` on food. To Python, `"Food"` and `"food"` are different. There is no error, only a wrong number.

```python
def total_for(expenses, category):
    wanted = category.lower()
    return sum(e["amount"] for e in expenses if e["category"].lower() == wanted)
```

Now it prints `16.5`. You found this because you worked out the answer yourself before you ran the code. Next time, **you type** the rule too: "Treat Food and food as the same category."

</details>

## Mistakes to watch for

| The AI may | You do, or type |
|---|---|
| Sound sure when it's wrong | Run the code, and check the result by hand |
| Use a function or package that doesn't exist, or an old way of doing things | Look in the official documentation before you install or use it |
| Write more than you need | **You type:** "What is the simplest version for a beginner?" |
| Hide errors, for example with an empty `except` | **You type:** "What happens when this fails?" |
| Put a password in the code | Keep it out of the code. See [secrets and environment variables](../handbook/security-best-practices.md#secrets--environment-variables) |

**Never paste** passwords, keys or other people's data into a chat.

## Your first project

Most of this is your own work. Use the prompts above when you're stuck.

Choose something small that you would use, such as an expense tracker. Leave logins, passwords and payments for later: mistakes there can hurt real people.

1. **Write down what it does,** in two or three sentences, and what it doesn't do.
2. **Build the smallest version that works:** add up a list of expenses that you typed into the code.
3. **Add one thing at a time:** read the expenses from a file, then show a total for each category, then save a report.
4. **After each step,** run it, try to break it, and save it with Git.
5. **Show it to someone.** What they find confusing is your next step.

Use a separate [virtual environment](setup-and-debugging/python_packaging_environment_debugging.md#4-virtual-environments) for each project, and write down the versions of the packages you install.

## What about "vibe coding"?

Andrej Karpathy used this name in 2025 for letting the AI write everything, and hardly looking at the code. It can be fun for a throwaway experiment. It's a poor way to learn, and risky for anything that people depend on, because nobody knows how to fix it.

## Are you learning, or only copying?

You're learning if you can answer yes:

- [ ] I can explain every line to a friend.
- [ ] I can change it to do something slightly different, without asking.
- [ ] I can write a small version again without AI.
- [ ] I know what happens with empty or wrong input.

Try one short exercise each week with no AI at all. It shows you what you really know.

**Next:** [AI coding for new code and maintenance](../handbook/ai_coding.md) · [Handbook: start here](../handbook/START_HERE.md)

---

Inspired by [How I would learn to code in 2026](https://www.youtube.com/watch?v=SnRLTuD_imI), a video by Aishwarya Srinivasan.
