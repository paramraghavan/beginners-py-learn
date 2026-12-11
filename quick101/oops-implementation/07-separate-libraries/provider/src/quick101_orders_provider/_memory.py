from quick101_orders_api import Order, OrderReader


class _MemoryOrderReader(OrderReader):
    def __init__(self) -> None:
        self._orders = {101: Order(101, "shipped")}

    def get(self, order_id: int) -> Order | None:
        return self._orders.get(order_id)


def create_reader() -> OrderReader:
    return _MemoryOrderReader()
