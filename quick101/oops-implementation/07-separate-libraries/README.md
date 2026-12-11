# 07 · Public API with a separately installed provider

Use this layout when the contract and the concrete implementation ship as separate Python libraries. The consumer imports one public package.

| Part | Responsibility |
|---|---|
| [contracts](contracts) | Publishes `Order`, `OrderReader`, and the public `get_order_reader()` factory. |
| [provider](provider) | Implements the contract and registers its private factory under the name `memory`. |
| [demo.py](demo.py) | Imports the public API and uses the selected reader. |

## Run it

From the main `oops-implementation` folder on macOS or Linux:

```bash
cd 07-separate-libraries
python3 -m venv .venv
.venv/bin/python -m pip install ./contracts ./provider
.venv/bin/python demo.py
```

On Windows, use `.venv\Scripts\python.exe` in place of `.venv/bin/python`. The build installs setuptools as needed. The examples themselves have no third-party runtime dependencies.

```text
shipped
Order not found
```

## What the consumer sees

```python
from quick101_orders_api import get_order_reader

reader = get_order_reader("memory")
print(reader.get(101))
```

The provider declares an [entry point](https://packaging.python.org/en/latest/specifications/entry-points/) in its `pyproject.toml`. The API searches installed package metadata for the requested provider, loads its factory, and checks that the result is an `OrderReader`. The public package can be installed on its own. Calling the factory without an installed provider of that name raises a `LookupError`.

To add a provider, create a separate project that depends on `quick101-orders-api`, subclass `OrderReader`, and register a factory with a distinct name in the `quick101.order_readers` entry-point group. Select the new name in application configuration. The service still calls `reader.get()`. Load providers from packages you trust because a provider runs in the consumer’s Python process.
