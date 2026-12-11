from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path

__all__ = ["Order", "OrderRepository", "open_repository"]


@dataclass(frozen=True)
class Order:
    id: int
    status: str


class OrderRepository(ABC):
    @abstractmethod
    def save(self, order: Order) -> None:
        """Insert the order or update it if its ID already exists."""

    @abstractmethod
    def get(self, order_id: int) -> Order | None:
        """Return an order by ID, or None if it is absent."""


def open_repository(database: str | Path | None = None) -> OrderRepository:
    """Open an in-memory repository or persist orders at database."""
    from _implementation import _MemoryRepository, _SQLiteRepository

    if database is None:
        return _MemoryRepository()
    return _SQLiteRepository(Path(database))
