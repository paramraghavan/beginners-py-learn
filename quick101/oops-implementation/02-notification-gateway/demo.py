from pathlib import Path
from tempfile import TemporaryDirectory

from api import Notifier, ShippingService, open_notifier


class RecordingNotifier(Notifier):
    def __init__(self) -> None:
        self.messages: list[tuple[str, str]] = []

    def send(self, recipient: str, message: str) -> None:
        self.messages.append((recipient, message))


if __name__ == "__main__":
    ShippingService(open_notifier()).notify_shipment("ana@example.com", 101)

    with TemporaryDirectory() as directory:
        outbox = Path(directory) / "outbox.jsonl"
        ShippingService(open_notifier(outbox)).notify_shipment("ana@example.com", 102)
        print("Outbox:", outbox.read_text(encoding="utf-8").strip())

    recorder = RecordingNotifier()
    ShippingService(recorder).notify_shipment("ana@example.com", 103)
    assert recorder.messages == [("ana@example.com", "Order 103 has shipped")]
    print("The test double captured the expected message.")
