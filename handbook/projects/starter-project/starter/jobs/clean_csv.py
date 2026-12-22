"""Sample job 1: check a CSV file and split it into good and rejected rows.

Shows: reading and writing CSV, checking data, reporting problems instead of hiding them.
"""
import csv
import logging
import re
from datetime import datetime

from starter.config import Config
from starter.errors import DataError
from starter.files import safe_write
from starter.result import Result

log = logging.getLogger(__name__)

COLUMNS = ["name", "email", "joined"]
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
DATES = [
    (re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}"), "%Y-%m-%d"),
    (re.compile(r"[0-9]{2}\.[0-9]{2}\.[0-9]{4}"), "%d.%m.%Y"),
    (re.compile(r"[0-9]{2} [A-Z][a-z]{2} [0-9]{4}"), "%d %b %Y"),
]


def run(config: Config) -> Result:
    source = config.clean_csv.input
    good, rejected, seen = [], [], set()

    try:
        with source.open(encoding="utf-8-sig", newline="") as file:   # -sig also accepts files saved by Excel
            reader = csv.DictReader(file)
            missing = set(COLUMNS) - set(reader.fieldnames or [])
            if missing:
                raise DataError(f"{source.name} has no column named: {', '.join(sorted(missing))}")
            for row in reader:
                try:
                    clean = check_row(row)
                    if clean["email"] in seen:
                        raise ValueError("this email is already in the file")
                except ValueError as error:           # one bad row must not stop the rest
                    rejected.append({"line": reader.line_num, "reason": error,
                                     **{column: row[column] for column in COLUMNS}})
                    log.warning("Line %d rejected: %s", reader.line_num, error)
                else:
                    seen.add(clean["email"])
                    good.append(clean)
    except OSError as error:
        raise DataError(f"Can't read {source}: {error.strerror}") from error
    except (UnicodeDecodeError, csv.Error) as error:
        raise DataError(f"{source} isn't a valid UTF-8 CSV file: {error}") from error

    write_csv(config.app.output_dir / "signups_clean.csv", COLUMNS, good)
    write_csv(config.app.output_dir / "signups_rejected.csv", ["line", "reason", *COLUMNS], rejected)
    return Result(done=len(good), failed=len(rejected))


def check_row(row: dict) -> dict:
    """Return a clean copy of the row, or raise ValueError saying what is wrong."""
    name, email, joined = ((row[column] or "").strip() for column in COLUMNS)
    if not name:
        raise ValueError("the name is empty")
    if not EMAIL.fullmatch(email):
        raise ValueError("not an email address")   # this text is logged, so leave personal data out
    return {"name": name, "email": email.lower(), "joined": clean_date(joined)}


def clean_date(text: str) -> str:
    for shape, date_format in DATES:
        if shape.fullmatch(text):
            try:
                return datetime.strptime(text, date_format).strftime("%Y-%m-%d")
            except ValueError:
                break                                 # right shape, but no such date
    raise ValueError(f"not a valid date: {text!r}")


def write_csv(path, columns: list[str], rows: list[dict]) -> None:
    with safe_write(path) as file:
        writer = csv.DictWriter(file, columns)
        writer.writeheader()
        writer.writerows(rows)
    log.info("Wrote %d rows to %s", len(rows), path)
