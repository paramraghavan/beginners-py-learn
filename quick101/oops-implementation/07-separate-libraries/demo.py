from quick101_orders_api import OrderReader, get_order_reader


def print_status(reader: OrderReader, order_id: int) -> None:
    order = reader.get(order_id)
    print(order.status if order else "Order not found")


if __name__ == "__main__":
    reader = get_order_reader("memory")
    print_status(reader, 101)
    print_status(reader, 999)
