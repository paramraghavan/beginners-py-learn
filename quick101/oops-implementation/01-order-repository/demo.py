from pathlib import Path
from tempfile import TemporaryDirectory

from api import Order, OrderRepository, open_repository


def mark_shipped(repository: OrderRepository, order_id: int) -> None:
    repository.save(Order(order_id, "shipped"))


if __name__ == "__main__":
    memory = open_repository()
    mark_shipped(memory, 101)
    print("In memory:", memory.get(101))
    print("Missing order:", memory.get(999))

    with TemporaryDirectory() as directory:
        database = Path(directory) / "orders.sqlite"
        mark_shipped(open_repository(database), 101)
        print("After reopening SQLite:", open_repository(database).get(101))
