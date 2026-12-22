"""The command line: read the options, start the job, turn errors into clear messages."""
import argparse
import logging
import signal
from pathlib import Path

from starter.config import load_config
from starter.errors import AppError
from starter.jobs import JOBS
from starter.log import setup_logging, stop_logging, timed

log = logging.getLogger(__name__)

EXIT_OK = 0
EXIT_BUG = 1
EXIT_SOME_FAILED = 3
EXIT_STOPPED = 130


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="starter", description="A starter project with sample jobs.")
    parser.add_argument("job", choices=sorted(JOBS), help="the job to run")
    parser.add_argument("--config", type=Path, default=Path("config.toml"), help="settings file (default: config.toml)")
    args = parser.parse_args(argv)

    signal.signal(signal.SIGTERM, _stop)          # servers send SIGTERM; treat it like Ctrl+C
    try:
        config = load_config(args.config)
        setup_logging(config.app)
        with timed(log, args.job):
            result = JOBS[args.job](config)
        log.info("%s: %d done, %d failed", args.job, result.done, result.failed)
        return EXIT_SOME_FAILED if result.failed else EXIT_OK
    except KeyboardInterrupt:
        log.warning("Stopped by the user")
        return EXIT_STOPPED
    except AppError as error:                     # a problem we expected and can explain
        log.error("%s", error)                    # also reaches the screen if logging hasn't started yet
        return error.exit_code
    except Exception:                             # a bug: keep the full details
        log.exception("Unexpected error. Please report it, with the log file.")
        return EXIT_BUG
    finally:
        stop_logging()


def _stop(signum, frame):
    raise KeyboardInterrupt
