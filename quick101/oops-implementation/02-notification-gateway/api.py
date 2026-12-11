from abc import ABC, abstractmethod
from pathlib import Path

__all__ = ["Notifier", "ShippingService", "open_notifier"]


class Notifier(ABC):
    @abstractmethod
    def send(self, recipient: str, message: str) -> None:
        """Deliver or queue a notification for the recipient."""


class ShippingService:
    def __init__(self, notifier: Notifier) -> None:
        self._notifier = notifier

    def notify_shipment(self, recipient: str, order_id: int) -> None:
        self._notifier.send(recipient, f"Order {order_id} has shipped")


def open_notifier(outbox: Path | None = None) -> Notifier:
    """Print notifications, or append them to an outbox file."""
    from _implementation import _ConsoleNotifier, _FileNotifier

    return _ConsoleNotifier() if outbox is None else _FileNotifier(outbox)
