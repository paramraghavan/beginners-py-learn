from api import OrderClient, OrderServiceError, open_order_client


def show_status(client: OrderClient, order_id: int) -> None:
    order = client.get(order_id)
    print(order.status if order else "Order not found")


if __name__ == "__main__":
    from _demo_server import demo_service

    with demo_service() as base_url:
        client = open_order_client(base_url)
        show_status(client, 101)
        show_status(client, 999)

        new_order = client.create("pending")
        print(f"Created order {new_order.id}: {new_order.status}")

        try:
            client.get(500)
        except OrderServiceError as error:
            print(error)
