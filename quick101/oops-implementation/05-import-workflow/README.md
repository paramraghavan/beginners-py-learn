# 05 · Shared import workflow with Template Method

Use a template method when the workflow is stable and one step varies. `import_sales()` is the public method. It runs the format-specific `_parse()` hook, trims product names, converts amounts to `Decimal`, and checks that amounts are finite and nonnegative.

```bash
python3 05-import-workflow/demo.py
```

```python
from api import get_importer

sales = get_importer("csv").import_sales("product,amount\n Tea ,12.50\n")
print(sales)
```

The two formats produce the same sale for the demo inputs. JSON uses a string for the amount to preserve its exact decimal text during parsing. The workflow returns a list only after every row passes. It raises `ValueError` for invalid input such as a negative amount.
