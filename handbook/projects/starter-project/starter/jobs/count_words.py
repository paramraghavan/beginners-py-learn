"""Sample job 3: process every text file in a folder, several at a time.

Shows: producer-consumer with several workers, a clean stop with Ctrl+C,
and skipping files that are already done.
"""
import hashlib
import json
import logging
import queue
import re
import threading
from collections import Counter
from pathlib import Path

from starter.config import Config
from starter.errors import DataError
from starter.files import safe_write
from starter.result import Result

log = logging.getLogger(__name__)

NO_MORE = object()                    # tells a worker to finish


def run(config: Config) -> Result:
    inbox = config.count_words.inbox
    output = config.app.output_dir / "word_counts"
    if not inbox.is_dir():
        raise DataError(f"Folder not found: {inbox}")

    files = queue.Queue(maxsize=100)  # at most 100 files wait, so memory use stays low
    results = queue.Queue()           # True for a success, False for a failure
    stop = threading.Event()

    def worker() -> None:
        while (path := files.get()) is not NO_MORE:
            if stop.is_set():
                continue              # empty the queue without doing the work
            try:
                process_file(path, output)
                results.put(True)
            except Exception:         # one bad file must not stop this worker
                log.exception("%s failed", path.name)
                results.put(False)

    workers = [threading.Thread(target=worker, name=f"worker-{number}")
               for number in range(1, config.count_words.workers + 1)]
    for thread in workers:
        thread.start()
    try:
        for path in sorted(inbox.glob("*.txt")):
            files.put(path)
        finish(files, workers)
    except BaseException:             # for example Ctrl+C: finish the current files, then stop
        stop.set()
        finish(files, workers)
        raise

    outcomes = [results.get() for _ in range(results.qsize())]
    return Result(done=outcomes.count(True), failed=outcomes.count(False))


def finish(files: queue.Queue, workers: list[threading.Thread]) -> None:
    for _ in workers:
        files.put(NO_MORE)            # one for each worker
    for thread in workers:
        thread.join()


def process_file(path: Path, output: Path) -> None:
    content = path.read_bytes()
    fingerprint = hashlib.sha256(content).hexdigest()
    target = output / f"{path.stem}.json"
    if already_done(target, fingerprint):
        log.info("%s: no change, skipped", path.name)
        return

    words = re.findall(r"[a-z']+", content.decode("utf-8").lower())
    with safe_write(target) as file:
        json.dump({"fingerprint": fingerprint, "words": len(words),
                   "top": Counter(words).most_common(3)}, file, indent=2)
    log.info("%s: %d words", path.name, len(words))


def already_done(target: Path, fingerprint: str) -> bool:
    try:
        return json.loads(target.read_text(encoding="utf-8"))["fingerprint"] == fingerprint
    except (FileNotFoundError, ValueError, KeyError, TypeError):
        return False                  # no result yet, or an unreadable one: do it again
