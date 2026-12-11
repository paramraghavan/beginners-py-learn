import csv
import io
import json
from collections.abc import Iterator

from api import SalesImporter


class _CsvImporter(SalesImporter):
    def _parse(self, text: str) -> Iterator[tuple[str, str]]:
        reader = csv.DictReader(io.StringIO(text, newline=""), strict=True)
        if reader.fieldnames != ["product", "amount"]:
            raise ValueError("Expected a CSV header with product and amount.")
        for row in reader:
            if None in row or row["product"] is None or row["amount"] is None:
                raise ValueError("Each CSV row must have two fields.")
            yield row["product"], row["amount"]


class _JsonImporter(SalesImporter):
    def _parse(self, text: str) -> Iterator[tuple[str, str]]:
        rows = json.loads(text)
        if not isinstance(rows, list):
            raise ValueError("Expected a JSON array of sales.")
        for row in rows:
            if not isinstance(row, dict):
                raise ValueError("Each JSON sale must be an object.")
            product, amount = row.get("product"), row.get("amount")
            if not isinstance(product, str) or not isinstance(amount, str):
                raise ValueError("Each JSON sale needs product and amount strings.")
            yield product, amount
