"""Logging: short messages on screen, and everything in a file."""
import json
import logging
import sys
import time
import uuid
from contextlib import contextmanager
from logging.handlers import RotatingFileHandler

from starter.config import AppSettings
from starter.errors import ConfigError

RUN_ID = uuid.uuid4().hex[:8]         # the same on every line of one run, so you can search for it


class AddRunId(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        record.run_id = RUN_ID
        return True


class JsonFormatter(logging.Formatter):
    """One JSON object per line, which log tools can search."""

    def format(self, record: logging.LogRecord) -> str:
        entry = {
            "time": self.formatTime(record, "%Y-%m-%dT%H:%M:%S%z"),
            "level": record.levelname,
            "run_id": record.run_id,
            "thread": record.threadName,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if record.exc_info:
            entry["error"] = self.formatException(record.exc_info)
        return json.dumps(entry, ensure_ascii=False)


def setup_logging(settings: AppSettings) -> None:
    """Call this once, when the program starts."""
    if settings.log_format == "json":
        file_format = JsonFormatter()
    else:
        file_format = logging.Formatter(
            "%(asctime)s %(levelname)-7s [%(run_id)s] %(threadName)s %(name)s: %(message)s")

    try:
        settings.log_file.parent.mkdir(parents=True, exist_ok=True)
        # Starts a new file at about 1 MB and keeps 5 old ones, so the disk doesn't fill up.
        to_file = RotatingFileHandler(settings.log_file, maxBytes=1_000_000, backupCount=5, encoding="utf-8")
    except OSError as error:
        raise ConfigError(f"Can't write the log file {settings.log_file}: {error.strerror}") from error
    to_file.setFormatter(file_format)

    to_screen = logging.StreamHandler(sys.stderr)
    to_screen.setFormatter(logging.Formatter("%(levelname)-7s %(message)s"))

    stop_logging()                    # don't write every line twice if this is called again
    logger = logging.getLogger("starter")
    logger.setLevel(settings.log_level)
    logger.propagate = False
    for handler in (to_file, to_screen):
        handler.addFilter(AddRunId())
        logger.addHandler(handler)


def stop_logging() -> None:
    logger = logging.getLogger("starter")
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()


@contextmanager
def timed(logger: logging.Logger, step: str):
    """Log how long a step takes, even if it fails."""
    logger.info("%s: started", step)
    start = time.perf_counter()
    try:
        yield
    except BaseException:
        logger.error("%s: stopped after %.2f s", step, time.perf_counter() - start)
        raise
    logger.info("%s: finished in %.2f s", step, time.perf_counter() - start)
