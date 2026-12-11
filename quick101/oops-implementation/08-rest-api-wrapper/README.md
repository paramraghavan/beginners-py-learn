# 08 · Wrap a REST API behind an abstract class

Use this pattern when Python code needs to fetch or update data through an HTTP service. Business code calls methods such as `get()` and `create()`. One implementation handles URL paths, HTTP methods, timeouts, JSON, and error translation.

| File | Responsibility |
|---|---|
| `api.py` | Defines `OrderClient`, the `Order` data type, the public factory, and the error callers can catch. |
| `_implementation.py` | Implements the interface with Python’s standard-library HTTP client. |
| `demo.py` | Shows how a caller creates a client and uses the public methods. |
| `_demo_server.py` | Starts a local mock service on a free port, with in-memory orders for the demo. |

## How the caller uses it

```python
from api import OrderClient, open_order_client

def show_status(client: OrderClient, order_id: int) -> None:
    order = client.get(order_id)
    print(order.status if order else "Order not found")

client = open_order_client(base_url, timeout=5.0)
show_status(client, 101)
new_order = client.create("pending")
print(new_order.id)
```

Here, `base_url` is the configured service URL. The demo supplies it automatically. Your app can pass a test implementation of `OrderClient` into `show_status()` without starting a server.

| Public call | HTTP behavior |
|---|---|
| `client.get(101)` | Sends `GET /orders/101`. A `200` response becomes an `Order`. A `404` becomes `None`. |
| `client.create("pending")` | Sends `POST /orders` with JSON. A `201` response becomes an `Order` with a server-assigned ID. |
| Service failure | The wrapper raises `OrderServiceError` for other HTTP errors, connection failures, timeouts, or invalid responses. The exception provides `status_code` when available. |

`create()` sends one request. If the connection fails after sending it, the server may already have created the order. A REST service can support idempotency keys when the client needs to retry writes safely.

## Run it

From the parent `oops-implementation` folder, run:

```bash
python3 08-rest-api-wrapper/demo.py
```

The demo uses only the Python standard library. It starts and stops the local server for you.

```text
shipped
Order not found
Created order 102: pending
Order service returned HTTP 503.
```

The wrapper can ship as a provider like the one in [example 07](../07-separate-libraries/README.md). The Python client can include the wrapper, while the service keeps its database and business logic on the server. [Python urllib.request documentation](https://docs.python.org/3.12/library/urllib.request.html)
