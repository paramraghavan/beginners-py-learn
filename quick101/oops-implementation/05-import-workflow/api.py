from abc import ABC, abstractmethod
from collections.abc import Iterable
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

__all__ = ["Sale", "SalesImporter", "get_importer"]


@dataclass(frozen=True)
class Sale:
    product: str
    amount: Decimal


class SalesImporter(ABC):
    def import_sales(self, text: str) -> list[Sale]:
        """Parse, clean, and validate every row before returning any sales."""
        sales: list[Sale] = []
        for number, (product, amount) in enumerate(self._parse(text), start=1):
            product = product.strip()
            try:
                value = Decimal(amount.strip())
            except InvalidOperation as error:
                raise ValueError(f"Row {number}: invalid amount") from error
            if not product or not value.is_finite() or value < 0:
                raise ValueError(f"Row {number}: product and nonnegative amount required")
            sales.append(Sale(product, value))
        return sales

    @abstractmethod
    def _parse(self, text: str) -> Iterable[tuple[str, str]]:
        """Read the input format and yield raw product and amount values."""


def get_importer(source_format: str) -> SalesImporter:
    from _implementation import _CsvImporter, _JsonImporter

    if source_format == "csv":
        return _CsvImporter()
    if source_format == "json":
        return _JsonImporter()
    raise ValueError(f"Unsupported source format: {source_format!r}")
