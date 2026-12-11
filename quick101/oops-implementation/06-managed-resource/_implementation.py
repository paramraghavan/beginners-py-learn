import gzip
from pathlib import Path
from typing import TextIO

from api import LineReader


def _open_stream(path: Path, *, compressed: bool) -> TextIO:
    if compressed:
        return gzip.open(path, "rt", encoding="utf-8")
    return path.open("r", encoding="utf-8")


class _StreamLineReader(LineReader):
    def __init__(self, stream: TextIO) -> None:
        self._stream = stream

    def read_line(self) -> str | None:
        line = self._stream.readline()
        return line.removesuffix("\n") if line else None

    def close(self) -> None:
        self._stream.close()
