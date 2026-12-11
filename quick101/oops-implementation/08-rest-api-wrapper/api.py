from abc import ABC, abstractmethod
from dataclasses import dataclass

__all__ = ["Order", "OrderClient", "OrderServiceError", "open_order_client"]


@dataclass(frozen=True)
class Order:
    id: int
    status: str


class OrderServiceError(RuntimeError):
    """The order service could not complete the request."""

    def __init__(self, message: str, *, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


class OrderClient(ABC):
    @abstractmethod
    def get(self, order_id: int) -> Order | None:
        """Fetch an order. Return None when the service reports it missing."""

    @abstractmethod
    def create(self, status: str) -> Order:
        """Create an order and return its server-assigned ID and status."""


def open_order_client(base_url: str, *, timeout: float = 5.0) -> OrderClient:
    """Configure a client for the order service."""
    from _implementation import _HttpOrderClient

    return _HttpOrderClient(base_url, timeout)
