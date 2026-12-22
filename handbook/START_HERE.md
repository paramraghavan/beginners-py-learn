# Python Handbook: Start Here

One handbook, three uses: **learn** Python, **look something up**, or **prepare for an interview**.

| You are | Go to |
|---|---|
| New to Python: high school, college, or a new career | [Route 1](#route-1-learn-python) |
| An experienced developer who needs an answer now | [Route 2](#route-2-look-something-up) |
| Preparing for an interview | [Route 3](#route-3-prepare-for-an-interview) |

---

## All sections

| # | Section | You learn to |
|---|---|---|
| | **A. Foundations** | |
| 1 | [Set up and run Python](python_basics.md#2-run-python) | Install, run, `.venv`, uv |
| 2 | [Values and variables](python_basics.md#3-values-and-numbers) | Numbers, money, names, `None` |
| 3 | [Text](python_basics.md#5-text), then [strings, regex and dates](python_strings_regex_dates.md) | Format, clean and search text |
| 4 | [Decisions and loops](python_basics.md#6-decisions) | `if`, `match`, `for`, `while` |
| 5 | [Collections](python_collections.md) | Lists, tuples, dictionaries, sets |
| 6 | [Functions](python_functions.md) | Arguments, results, scope, closures |
| 7 | [Errors and debugging](python_errors_debugging.md) | Read a traceback, find the cause |
| 8 | [Files and data](python_files_data.md) | Text, CSV, JSON, TOML, YAML |
| 9 | [Modules and packages](python_modules_packages.md) | Split a program, add libraries |
| | **B. Everyday Python** | |
| 10 | [Comprehensions and generators](python_iterators_generators.md) | Short loops, large data |
| 11 | [Classes and dataclasses](python_oop.md) | Model your data |
| 12 | [Decorators and context managers](python_decorators_context_managers.md) | Wrap extra work around code |
| 13 | [Type hints](python_type_hints.md) | Find mistakes before you run |
| 14 | [Standard library toolbox](python_stdlib_toolbox.md) | Use what comes with Python |
| 15 | [Testing and code quality](python_testing.md) | Know that it works |
| | **C. Deeper** | |
| 16 | [How Python works](python_internals.md) | Objects, memory, the GIL |
| 17 | [Concurrency](python_concurrency.md) | Threads, processes, asyncio |
| 18 | [Design patterns](python_design_patterns.md) and [APIs](web-development-guide.md) | Organize larger programs |
| 19 | [Performance](python_performance.md) | Measure, then improve |
| | **D. Interview** | |
| 20 | [Big-O](python_algorithms_interview.md#1-big-o-in-one-table), and [in depth](big_o_notation.md) | Say how fast code is |
| 21 | [Algorithm patterns](python_algorithms_interview.md#3-which-pattern) | Recognize the kind of problem |
| 22 | [Interview questions](python_interview_questions.md) | Explain it aloud |
| | **E. Reference** | |
| 23 | [Syntax on one page](python_syntax_card.md) | Remember the spelling |
| 24 | [Where next](#where-next) | Web, data, cloud, machine learning |
| | **F. Working with AI** | |
| 25 | [AI coding](ai_coding.md) | New code, maintenance, cost and testing with an AI assistant |

---

## Route 1: learn Python

You need a computer and no experience. Type the examples yourself, change them, and run them again.

[Python 101](https://paramraghavan.github.io/sparksql-awsglue/python-101.html) is the slow, step-by-step version of sections 1 to 9. Read a topic there first. Then use the section here to review and practice.

| Step | Sections | Then build |
|---|---|---|
| 1 | 1 to 4 | A number guessing game |
| 2 | 5 and 6 | A spending tracker |
| 3 | 7 to 9 | A report that reads a CSV file and skips bad rows |
| 4 | 10, 11 and 15 | Add classes and tests to your report |
| 5 | Choose from 12 to 14 | Copy the [starter project](projects/starter-project/README.md), and make it yours |

Skip sections 16 to 22 for now. More practice: [exercises](../src/exercises/).

**Stuck?** [Look up the error message](python_errors_debugging.md#2-look-up-a-message) · [Check my Python setup](../quick101/setup-and-debugging/check-my-python-setup.md)

---

## Route 2: look something up

| I need | Go to |
|---|---|
| The spelling of something | [Syntax on one page](python_syntax_card.md) |
| A list, dictionary or set operation | [Collections: jump to a task](python_collections.md#2-jump-to-a-task) |
| To format, clean or search text | [Strings, regex and dates](python_strings_regex_dates.md#1-which-tool-should-i-use) |
| To convert a time zone | [Dates and time zones](python_stdlib_toolbox.md#3-dates-and-time-zones) |
| To understand an error message | [Look up a message](python_errors_debugging.md#2-look-up-a-message) |
| To retry after a failure | [Try again](python_errors_debugging.md#try-again-after-a-temporary-problem) |
| To read or write a file format | [Which format?](python_files_data.md#1-which-format) |
| To fix an import | [Fix import problems](python_modules_packages.md#6-fix-import-problems) |
| A `pyproject.toml` to copy | [Describe the project](python_modules_packages.md#4-describe-the-project-in-pyprojecttoml) |
| A decorator or a `with` template | [Decorators and context managers](python_decorators_context_managers.md) |
| The right type hint | [Which hint?](python_type_hints.md#2-which-hint-do-i-write) |
| A tool from the standard library | [Find a tool by task](python_stdlib_toolbox.md#1-find-a-tool-by-task) |
| A pytest feature | [Which pytest tool?](python_testing.md#5-which-pytest-tool) |
| Threads, processes or asyncio | [Which one?](python_concurrency.md#1-which-one-should-i-use) |
| To make a program faster | [The usual fixes](python_performance.md#3-the-usual-fixes) |
| A design pattern | [Design patterns](python_design_patterns.md) |
| To use an AI assistant well, or a prompt to copy | [AI coding](ai_coding.md) |
| What is new in Python | [New in recent versions](python_syntax_card.md#11-new-in-recent-versions) |

---

## Route 3: prepare for an interview

| Time you have | Do |
|---|---|
| **One evening** | [Interview questions](python_interview_questions.md), sections 2 to 4 and 7. Then [which pattern?](python_algorithms_interview.md#3-which-pattern) |
| **One week** | Sections 5, 6, 10 and 12, a part of [interview questions](python_interview_questions.md) each day, and one easy problem for each pattern |
| **One month** | Add 11, 16 and 17, one pattern every two days with its [practice problems](python_algorithms_interview.md#13-practice-plan), and two [timed tests](standardized_coding_test/README.md) |

Most sections end with **Explain it aloud**. Say your answer before you open it. You will notice at once what you don't know yet.

---

## Where next

| You want to | Read |
|---|---|
| Build websites and APIs | [Web development](web-development-guide.md) |
| Use databases | [Database operations](database-operations-guide.md) |
| Work with tables | [pandas](pandas_dataframe/pandas_dataframe_tutorial.md) |
| Do machine learning | [ML workflow](ml-workflow-guide.md) |
| Put programs on servers | [Cloud and DevOps](cloud-devops-guide.md) |
| Keep programs safe | [Security](security-best-practices.md) |
| Build something larger | [Projects](projects/README.md) |
| Follow a plan for a job | [Data engineer](paths/data-engineer-path.md) · [Data scientist](paths/data-scientist-path.md) · [Software engineer](paths/software-engineer-path.md) · [DevOps engineer](paths/devops-engineer-path.md) |
| Read everything in one long book | [Study guide](python-study-guide.md) |
