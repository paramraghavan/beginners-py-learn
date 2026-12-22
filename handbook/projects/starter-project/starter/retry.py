"""Try again when a problem is likely to pass."""
import functools
import logging
import random
import time

log = logging.getLogger(__name__)


def retry(*exceptions: type[Exception], attempts: int = 3, first_wait: float = 0.5):
    """Retry only the given exceptions, waiting twice as long each time.

    Never use it for every Exception: bad data fails the same way every time.
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            wait = first_wait
            for attempt in range(1, attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as error:
                    if attempt == attempts:
                        raise
                    # A little randomness stops many programs from retrying at the same moment.
                    pause = wait * random.uniform(0.8, 1.2)
                    log.warning("Attempt %d of %d failed (%s). Trying again in %.1f s",
                                attempt, attempts, error, pause)
                    time.sleep(pause)
                    wait *= 2
        return wrapper
    return decorator
