"""Sample job 2: download records from a web API and save them in a SQLite database.

Shows: a thread pool, timeouts, retries, and a save that is safe to repeat.
"""
import http.client
import json
import logging
import sqlite3
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import closing

from starter.config import Config, FetchApiSettings
from starter.errors import ServiceError, TemporaryServiceError
from starter.result import Result
from starter.retry import retry

log = logging.getLogger(__name__)

TRY_AGAIN = {429, 500, 502, 503, 504}         # too many requests, or a problem on their side


def run(config: Config) -> Result:
    settings = config.fetch_api
    ids = range(settings.first_id, settings.last_id + 1)
    records, last_error = [], None

    with ThreadPoolExecutor(max_workers=settings.workers, thread_name_prefix="fetch") as pool:
        futures = {pool.submit(fetch_one, settings, number): number for number in ids}
        try:
            for future in as_completed(futures):
                try:
                    records.append(future.result())
                except ServiceError as error:         # keep going with the other records
                    last_error = error
                    log.error("Record %d failed: %s", futures[future], error)
        except KeyboardInterrupt:
            pool.shutdown(wait=False, cancel_futures=True)   # don't start the waiting downloads
            raise

    if not records:
        raise ServiceError(f"No record could be downloaded. Last problem: {last_error}")
    save(config.app.output_dir / "posts.db", records)
    return Result(done=len(records), failed=len(ids) - len(records))


@retry(TemporaryServiceError, attempts=3)
def fetch_one(settings: FetchApiSettings, number: int) -> tuple[int, str]:
    request = urllib.request.Request(f"{settings.url}/{number}", headers={"User-Agent": "python-starter"})
    if settings.token:
        # "unredirected": the token isn't passed on if the server sends us to another address
        request.add_unredirected_header("Authorization", f"Bearer {settings.token}")
    try:
        with urllib.request.urlopen(request, timeout=settings.timeout_seconds) as response:
            record = json.load(response)
        return int(record["id"]), str(record["title"])
    except urllib.error.HTTPError as error:
        error.close()
        kind = TemporaryServiceError if error.code in TRY_AGAIN else ServiceError
        raise kind(f"the service answered {error.code}") from error
    except (OSError, http.client.HTTPException) as error:   # no connection, a timeout, or cut off halfway
        raise TemporaryServiceError(f"can't reach the service: {error}") from error
    except (ValueError, KeyError, TypeError) as error:
        raise ServiceError(f"the answer has an unexpected format: {error!r}") from error


def save(path, records: list[tuple[int, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    # closing() closes the file; "with connection" saves all the rows, or none if there's an error
    with closing(sqlite3.connect(path)) as connection, connection:
        connection.execute("CREATE TABLE IF NOT EXISTS posts (id INTEGER PRIMARY KEY, title TEXT NOT NULL)")
        # Insert new rows and update existing ones, so running twice never makes duplicates.
        # Always use ? for values. Building SQL from text allows SQL injection.
        connection.executemany(
            "INSERT INTO posts (id, title) VALUES (?, ?) "
            "ON CONFLICT (id) DO UPDATE SET title = excluded.title", records)
    log.info("Saved %d records in %s", len(records), path)
