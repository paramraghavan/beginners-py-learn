from http.client import HTTPException
import json
from math import isfinite
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from api import Order, OrderClient, OrderServiceError


class _HttpOrderClient(OrderClient):
    def __init__(self, base_url: str, timeout: float) -> None:
        url = urlsplit(base_url)
        if url.scheme not in {"http", "https"} or not url.hostname or url.query or url.fragment:
            raise ValueError("Use an HTTP or HTTPS base URL without a query or fragment.")
        if url.username is not None:
            raise ValueError("Use a base URL without credentials.")
        if not isfinite(timeout) or timeout <= 0:
            raise ValueError("Timeout must be finite and greater than zero.")
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout

    def get(self, order_id: int) -> Order | None:
        if type(order_id) is not int or order_id <= 0:
            raise ValueError("Order ID must be a positive integer.")
        try:
            order = self._request("GET", f"/orders/{order_id}", expected_status=200)
        except OrderServiceError as error:
            if error.status_code == 404:
                return None
            raise
        if order.id != order_id:
            raise OrderServiceError("Order service returned a different order ID.")
        return order

    def create(self, status: str) -> Order:
        if not isinstance(status, str) or not status.strip():
            raise ValueError("Order status must be a nonblank string.")
        return self._request("POST", "/orders", expected_status=201, body={"status": status})

    def _request(
        self,
        method: str,
        path: str,
        *,
        expected_status: int,
        body: dict[str, str] | None = None,
    ) -> Order:
        headers = {"Accept": "application/json"}
        data = None
        if body is not None:
            data = json.dumps(body).encode("utf-8")
            headers["Content-Type"] = "application/json"

        request = Request(self._base_url + path, data=data, headers=headers, method=method)
        try:
            with urlopen(request, timeout=self._timeout) as response:
                if response.status != expected_status:
                    raise OrderServiceError(
                        f"Unexpected HTTP status {response.status} from order service.",
                        status_code=response.status,
                    )
                payload = response.read()
        except HTTPError as error:
            error.close()
            raise OrderServiceError(
                f"Order service returned HTTP {error.code}.", status_code=error.code
            ) from error
        except (OSError, HTTPException) as error:
            raise OrderServiceError(
                "Could not complete the HTTP request to the order service."
            ) from error

        try:
            order = json.loads(payload.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise OrderServiceError("Order service returned invalid JSON.") from error

        if not isinstance(order, dict):
            raise OrderServiceError("Order service response must be a JSON object.")
        order_id, status = order.get("id"), order.get("status")
        if type(order_id) is not int or order_id <= 0:
            raise OrderServiceError("Order service returned an invalid order ID.")
        if not isinstance(status, str) or not status.strip():
            raise OrderServiceError("Order service returned an invalid order status.")
        return Order(order_id, status)
