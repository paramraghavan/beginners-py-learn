# 03 · Factory-selected report formats

Use this pattern when the application offers a choice of output formats. The format string can come from a CLI option, UI selection, or configuration file.

```bash
python3 03-report-exporter/demo.py csv
python3 03-report-exporter/demo.py json
```

```python
from api import SalesRow, get_exporter

exporter = get_exporter("csv")
print(exporter.render([SalesRow("Coffee, dark roast", 3)]))
```

Both exporters use the same `SalesRow` and return text. The CSV implementation handles quoting the comma in the product name. The JSON implementation uses different serialization rules and preserves row order. An unrecognized format raises `ValueError`.
