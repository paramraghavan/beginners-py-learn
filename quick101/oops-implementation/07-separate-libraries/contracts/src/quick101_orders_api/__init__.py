from abc import ABC, abstractmethod
from dataclasses import dataclass
from importlib.metadata import entry_points

__all__ = ["Order", "OrderReader", "get_order_reader"]


@dataclass(frozen=True)
class Order:
    id: int
    status: str


class OrderReader(ABC):
    @abstractmethod
    def get(self, order_id: int) -> Order | None:
        """Return the order if it exists."""


def get_order_reader(provider: str) -> OrderReader:
    """Load a named provider registered by an installed library."""
    matches = entry_points(group="quick101.order_readers", name=provider)
    if not matches:
        raise LookupError(f"No order reader named {provider!r}. Install a provider library.")
    if len(matches) > 1:
        raise LookupError(f"More than one order reader registered the name {provider!r}.")

    (entry_point,) = matches
    factory = entry_point.load()
    reader = factory()
    if not isinstance(reader, OrderReader):
        raise TypeError(f"Provider {provider!r} must return an OrderReader.")
    return reader
