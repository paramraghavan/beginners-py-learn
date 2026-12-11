from contextlib import closing
from pathlib import Path
import sqlite3

from api import Order, OrderRepository


class _MemoryRepository(OrderRepository):
    def __init__(self) -> None:
        self._orders: dict[int, Order] = {}

    def save(self, order: Order) -> None:
        self._orders[order.id] = order

    def get(self, order_id: int) -> Order | None:
        return self._orders.get(order_id)


class _SQLiteRepository(OrderRepository):
    def __init__(self, path: Path) -> None:
        self._path = path
        with closing(sqlite3.connect(self._path)) as connection, connection:
            connection.execute(
                "CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY, status TEXT NOT NULL)"
            )

    def save(self, order: Order) -> None:
        with closing(sqlite3.connect(self._path)) as connection, connection:
            connection.execute(
                """
                INSERT INTO orders (id, status) VALUES (?, ?)
                ON CONFLICT(id) DO UPDATE SET status = excluded.status
                """,
                (order.id, order.status),
            )

    def get(self, order_id: int) -> Order | None:
        with closing(sqlite3.connect(self._path)) as connection:
            row = connection.execute(
                "SELECT id, status FROM orders WHERE id = ?", (order_id,)
            ).fetchone()
        return Order(*row) if row else None
