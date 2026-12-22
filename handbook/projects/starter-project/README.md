# Starter Project: Copy It and Make It Yours

A small, working Python project with the plumbing already done. Copy the folder, keep the sample job closest to your idea, and replace its middle part.

- **Students:** a tidy base for a class project or a portfolio.
- **Experienced developers:** a base for scripts and scheduled jobs at work. See [Before you use it at work](#before-you-use-it-at-work).

It needs **Python 3.11 or later** and nothing else. There are no libraries to install.

## Run it

```bash
cd handbook/projects/starter-project
```

```bash
python -m starter clean-csv
```

On a Mac or Linux, you may need `python3` instead of `python`. Results go to `output/`, and the log goes to `logs/starter.log`.

| Sample job | What it does | What you learn from it |
|---|---|---|
| `clean-csv` | Checks a sign-up sheet. Good rows go to one file, and bad rows go to another with the reason. | CSV files, checking input, reporting problems |
| `count-words` | Counts the words in every text file in a folder, several files at a time | Producer-consumer, stopping cleanly, skipping finished work |
| `fetch-api` | Downloads records from a free test service into a SQLite database | Thread pool, timeouts, retries, saving without duplicates |

`clean-csv` rejects 4 of its 7 sample rows on purpose, so that you can see how problems are reported.

Run the tests:

```bash
python -m unittest
```

## What is already done for you

| Plumbing | Where | What it does |
|---|---|---|
| **Logging** | `starter/log.py` | Short messages on screen, full details in a file. Old log files are removed automatically. Every line has a run number, so you can find one run. |
| **Error handling** | `starter/errors.py`, `starter/cli.py` | Expected problems give one clear message. Bugs are logged in full. |
| **Settings** | `config.toml`, `starter/config.py` | Checks names, types and values before any work starts |
| **Retries** | `starter/retry.py` | Tries again after temporary problems, and waits longer each time |
| **Safe files** | `starter/files.py` | Never leaves a half-written file behind |
| **Command line** | `starter/cli.py` | Options, `--help`, exit codes, and a clean stop with Ctrl+C |
| **Tests** | `tests/` | Use temporary folders and a small local web server, so they need no internet |

**How one run works:**

```text
command -> read and check settings -> start logging -> run the job -> print a summary -> exit code
                                                           |
                                          any error ends up in cli.py
```

**Exit codes** tell a scheduler what happened:

| Code | Meaning |
|---|---|
| 0 | Everything worked |
| 1 | A bug: see the log file |
| 2 | A wrong setting or option |
| 3 | Finished, but some items failed or were rejected |
| 4 | The input can't be used |
| 5 | Another system refused or didn't answer |
| 130 | Stopped with Ctrl+C, or by the server |

## Make it yours

### 1. Copy the folder

Copy `starter-project` somewhere else and give it your own name. Check that `python -m unittest` still passes.

### 2. Change the settings first

Try your own file before you change any code. In `config.toml`:

```toml
[clean_csv]
input = "my_data/members.csv"
```

### 3. Add your own job

This example adds up spending from a file called `sample_data/spending.csv`:

```text
item,amount
bus,2.50
lunch,7.25
book,free
```

Create `starter/jobs/total_spending.py`:

```python
"""Add up the amounts in a spending file."""
import csv
import logging
from decimal import Decimal, InvalidOperation

from starter.config import Config
from starter.errors import DataError
from starter.result import Result

log = logging.getLogger(__name__)


def run(config: Config) -> Result:
    source = config.total_spending.input
    total, done, failed = Decimal("0"), 0, 0
    try:
        with source.open(encoding="utf-8-sig", newline="") as file:
            for row in csv.DictReader(file):
                try:
                    total += Decimal(row["amount"])      # Decimal, not float, for money
                    done += 1
                except (InvalidOperation, TypeError):
                    failed += 1
                    log.warning("%s: not an amount: %r", row["item"], row["amount"])
    except OSError as error:
        raise DataError(f"Can't read {source}: {error.strerror}") from error
    except KeyError as error:
        raise DataError(f"{source.name} has no column named {error}") from error
    log.info("Total: %s", total)
    return Result(done=done, failed=failed)
```

Add its settings to `starter/config.py`, above `class Config`:

```python
@dataclass(frozen=True)
class TotalSpendingSettings:
    input: Path = Path("sample_data/spending.csv")

    def check(self) -> None:
        pass
```

Then add one line inside `class Config`:

```python
    total_spending: TotalSpendingSettings
```

Finally, add the job to `starter/jobs/__init__.py`:

```python
from starter.jobs import clean_csv, count_words, fetch_api, total_spending

JOBS = {
    "clean-csv": clean_csv.run,
    "count-words": count_words.run,
    "fetch-api": fetch_api.run,
    "total-spending": total_spending.run,
}
```

Run it:

```bash
python -m starter total-spending
```

```text
INFO    total-spending: started
WARNING book: not an amount: 'free'
INFO    Total: 9.75
INFO    total-spending: finished in 0.00 s
INFO    total-spending: 2 done, 1 failed
```

You wrote only the job. Logging, errors, timing and exit codes came with the project.

### 4. Remove what you don't need

For each sample job you don't want, delete its file in `starter/jobs/`, its line in `JOBS`, its settings class and line in `config.py`, its section in `config.toml`, and its tests.

### 5. Rename it

Replace the word `starter` with your project's name everywhere: the `starter/` folder, the imports, `pyproject.toml`, and `getLogger("starter")` in `log.py`. Replace `STARTER_` in the names of the environment variables too. Run the tests again.

## Ideas

| Start from | At school | At work |
|---|---|---|
| `clean-csv` | Exam marks, sports results, a book list | Check files from a customer or another team before loading them |
| `count-words` | Find the most common words in a book, rename photos | Process files that arrive in a folder |
| `fetch-api` | Weather, quiz questions, space photos | Copy data from an internal service into a database |

## Add a rule: three examples

- **A new error message:** raise `DataError("...")` for a problem in the input. You don't need to change `cli.py`.
- **Retry something:** put `@retry(TemporaryServiceError)` above a function that calls another system. Use it only when repeating the call does no harm. Repeating "send the payment" could pay twice.
- **More detail in the log:** use `log.debug(...)` and run with more detail:

  ```bash
  STARTER_LOG_LEVEL=DEBUG python -m starter count-words
  ```

  In Windows PowerShell, run `$env:STARTER_LOG_LEVEL = "DEBUG"` first.

## Before you use it at work

- [ ] **Rules:** check your company's rules on using outside code, and on which data you may process.
- [ ] **Passwords and keys:** keep them out of `config.toml` and Git. `fetch-api` reads its token from `STARTER_API_TOKEN`. Use your company's secret store if it has one.
- [ ] **Personal data:** the log leaves out email addresses. The rejected file does contain the original rows, so protect it like the input.
- [ ] **Web addresses:** use `https://` for anything outside your own computer.
- [ ] **Logs:** set `log_format = "json"` if your company uses a log tool.
- [ ] **Alerts:** make your scheduler report any exit code other than 0. Decide whether 3 is an alert or a warning.
- [ ] **Two runs at once:** this project doesn't prevent them. Set your scheduler to allow one run at a time.
- [ ] **Large files:** `clean-csv` keeps the rows in memory. For millions of rows, write them as you read.
- [ ] **Database:** SQLite suits one computer. For a shared database, change `save()` in `fetch_api.py` and keep the `?`-style parameters.
- [ ] **Tests:** add one for each rule you change, and run them before every release.

## Read more

- [Python Design Patterns](../../python_design_patterns.md): producer-consumer, thread pool and more
- [Strings, Regular Expressions and Dates](../../python_strings_regex_dates.md): the checks used in `clean-csv`
- [Check my Python setup](../../../quick101/setup-and-debugging/check-my-python-setup.md): if a library or folder isn't found
- [Bigger project plans](../README.md): web app, data pipeline, machine learning, chat and online shop
