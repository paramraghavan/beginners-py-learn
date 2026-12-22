"""Write files safely."""
import os
from contextlib import contextmanager
from pathlib import Path


@contextmanager
def safe_write(path: Path):
    """Write to a temporary file first, then swap it in.

    If the program stops halfway, the old file is still complete.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    try:
        with temporary.open("w", encoding="utf-8", newline="") as file:
            yield file
        os.replace(temporary, path)
    except BaseException:
        temporary.unlink(missing_ok=True)
        raise
