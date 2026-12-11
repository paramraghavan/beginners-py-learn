import json
from pathlib import Path

from api import Notifier


class _ConsoleNotifier(Notifier):
    def send(self, recipient: str, message: str) -> None:
        print(f"{recipient}: {message}")


class _FileNotifier(Notifier):
    def __init__(self, outbox: Path) -> None:
        self._outbox = outbox

    def send(self, recipient: str, message: str) -> None:
        record = json.dumps({"recipient": recipient, "message": message})
        with self._outbox.open("a", encoding="utf-8") as stream:
            stream.write(record + "\n")
