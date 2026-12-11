"""A local mock order service for running the demo offline."""

from collections.abc import Iterator
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from threading import Thread


@contextmanager
def demo_service() -> Iterator[str]:
    orders = {101: {"id": 101, "status": "shipped"}}

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            if self.path == "/orders/500":
                self._respond(503, {"error": "Service temporarily unavailable"})
                return
            prefix, _, order_id = self.path.rpartition("/")
            order = None
            if prefix == "/orders" and order_id.isascii() and order_id.isdigit():
                order = orders.get(int(order_id))
            if order is None:
                self._respond(404, {"error": "Order not found"})
                return
            self._respond(200, order)

        def do_POST(self) -> None:
            if self.path != "/orders":
                self._respond(404, {"error": "Endpoint not found"})
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
                payload = json.loads(self.rfile.read(length)) if 0 < length <= 4096 else None
            except (UnicodeDecodeError, ValueError):
                payload = None
            status = payload.get("status") if isinstance(payload, dict) else None
            if not isinstance(status, str) or not status.strip():
                self._respond(400, {"error": "Status is required"})
                return

            order_id = max(orders) + 1
            order = {"id": order_id, "status": status}
            orders[order_id] = order
            self._respond(201, order)

        def _respond(self, status: int, body: dict[str, str | int]) -> None:
            data = json.dumps(body).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, format: str, *args: object) -> None:
            pass

    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        worker = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.05})
        worker.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}"
        finally:
            server.shutdown()
            worker.join()
