from abc import ABC, abstractmethod
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

__all__ = ["LineReader", "open_reader"]


class LineReader(ABC):
    @abstractmethod
    def read_line(self) -> str | None:
        """Read one line without its newline, or return None at end of input."""

    @abstractmethod
    def close(self) -> None:
        """Close the reader. Repeated calls are safe."""


@contextmanager
def open_reader(path: Path, *, compressed: bool = False) -> Iterator[LineReader]:
    """Open a UTF-8 text or gzip file and close it when the with block exits."""
    from _implementation import _StreamLineReader, _open_stream

    reader = _StreamLineReader(_open_stream(path, compressed=compressed))
    try:
        yield reader
    finally:
        reader.close()
