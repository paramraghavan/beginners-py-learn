from abc import ABC, abstractmethod
from collections.abc import Sequence
from dataclasses import dataclass

__all__ = ["SalesRow", "ReportExporter", "get_exporter"]


@dataclass(frozen=True)
class SalesRow:
    product: str
    units: int


class ReportExporter(ABC):
    @abstractmethod
    def render(self, rows: Sequence[SalesRow]) -> str:
        """Return a text report, preserving the order of rows."""


def get_exporter(format_name: str) -> ReportExporter:
    from _implementation import _CsvExporter, _JsonExporter

    if format_name == "csv":
        return _CsvExporter()
    if format_name == "json":
        return _JsonExporter()
    raise ValueError(f"Unsupported report format: {format_name!r}. Choose csv or json.")
