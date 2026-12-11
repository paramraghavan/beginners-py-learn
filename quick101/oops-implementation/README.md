# Python APIs with abstract classes

A Python API is the set of types and functions that callers rely on. Here, an abstract base class (ABC) defines the operations an implementation must provide. A factory returns an implementation through that public contract, or the caller passes one into a service through dependency injection.

For example, an order repository exposes `get()` and `save()`. The same caller code can work with an in-memory dictionary, SQLite, or a future PostgreSQL implementation. The public contract should document behavior as well as method names, including what happens for a missing order.

## Examples

| Folder | Use it when | How the caller gets an implementation |
|---|---|---|
| [01 · Order repository](01-order-repository/README.md) | The same domain operations need to work with different storage backends. | Call `open_repository()` with an optional database path. |
| [02 · Notification gateway](02-notification-gateway/README.md) | Business logic sends notifications and needs a test double or a different delivery channel. | Pass a `Notifier` into `ShippingService`. |
| [03 · Report exporter](03-report-exporter/README.md) | One result needs multiple output formats. | Call `get_exporter("csv")` or `get_exporter("json")`. |
| [04 · Pricing strategy](04-pricing-strategy/README.md) | The application selects a business rule according to the customer or configuration. | Pass a `PricingRule` into `price()`. |
| [05 · Import workflow](05-import-workflow/README.md) | Sources differ but cleaning and validation must follow the same workflow. | Call `get_importer()` and run the shared workflow. |
| [06 · Managed resource](06-managed-resource/README.md) | Different implementations need one way to use and release a file, connection, or stream. | Use `with open_reader(...) as reader`. |
| [07 · Separate libraries and plugins](07-separate-libraries/README.md) | A separately installed library provides the implementation. | Import `get_order_reader()` from the API package. It discovers the installed provider by name. |
| [08 · REST API wrapper](08-rest-api-wrapper/README.md) | Application code calls a service over HTTP. | Call `open_order_client(base_url)` and use `get()` or `create()`. |

## Run the examples

Use Python 3.11 or newer. From this folder, examples 01–06 and 08 run with the standard library.

```bash
python3 01-order-repository/demo.py
python3 02-notification-gateway/demo.py
python3 03-report-exporter/demo.py csv
python3 03-report-exporter/demo.py json
python3 04-pricing-strategy/demo.py
python3 05-import-workflow/demo.py
python3 06-managed-resource/demo.py
python3 08-rest-api-wrapper/demo.py
```

Example 07 has its own [installation steps](07-separate-libraries/README.md) because it uses two real Python distributions.

## Follow the call across the boundary

- `api.py` defines the public types, their behavior, and the supported way to obtain an instance. Start here when reading an example.
- `_implementation.py` holds the details. The small examples keep it beside `api.py` and import it inside the factory after the contract has loaded.
- `demo.py` acts as the consumer. Its application code uses the public contract. It can supply a compatible implementation where the API accepts one.
- Example 07 moves the contract and implementation into separately installable libraries. The provider depends on the API. The API discovers the provider by name through package metadata.

`@abstractmethod` prevents Python from instantiating a subclass that leaves required methods abstract. Type annotations help catch incompatible signatures during type checking. Tests still verify that implementations honor the promised behavior. An ABC is most useful when a capability has multiple implementations, an extension point, or a shared workflow. A plain function can be enough for a single simple behavior.

A leading underscore marks an implementation detail by convention. A caller who installs the library can inspect its Python code. If the implementation must remain confidential, run that logic on a server and distribute a client that implements the public interface by calling the service.

## Separate API and implementation libraries without HTTP

Install both libraries in the same Python environment. The application imports the API library, which defines the abstract class and exposes a factory. The implementation library supplies the concrete class. The factory discovers the installed implementation and returns it through the public interface.

```python
from quick101_orders_api import get_order_reader

reader = get_order_reader("memory")
order = reader.get(101)
```

In [example 07](07-separate-libraries/README.md), this is an ordinary Python method call in the same process. It needs no REST endpoint, HTTP request, or server. The API package can be installed on its own, and creating a reader requires a corresponding provider to be installed. You can switch providers while keeping the application’s calls to `reader.get()` the same.

This setup gives callers a stable interface and keeps the concrete class out of application code. Someone with access to the installed provider can still inspect it. The two-library design provides encapsulation. Confidentiality requires keeping the implementation outside the user’s environment.

## What `__all__` means

In the order repository’s `api.py`, this list documents the module’s public exports.

```python
__all__ = ["Order", "OrderRepository", "open_repository"]
```

`from api import *` imports only the three names in the list. Explicit imports follow the usual rules. For example, `from api import Path` still works here because `api.py` imports `Path`, even though it leaves `Path` out of `__all__`. Application code should import the public names it uses.

```python
from api import Order, open_repository
```

[Python abstract base classes](https://docs.python.org/3/library/abc.html) · [Python packaging entry points](https://packaging.python.org/en/latest/specifications/entry-points/)
