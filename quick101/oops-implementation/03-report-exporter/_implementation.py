import csv
import io
import json
from collections.abc import Sequence
from dataclasses import asdict

from api import ReportExporter, SalesRow


class _CsvExporter(ReportExporter):
    def render(self, rows: Sequence[SalesRow]) -> str:
        buffer = io.StringIO(newline="")
        writer = csv.writer(buffer, lineterminator="\n")
        writer.writerow(["product", "units"])
        writer.writerows((row.product, row.units) for row in rows)
        return buffer.getvalue()


class _JsonExporter(ReportExporter):
    def render(self, rows: Sequence[SalesRow]) -> str:
        return json.dumps([asdict(row) for row in rows], ensure_ascii=False)
