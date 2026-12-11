# 01 · Repository with interchangeable storage

Use a repository when application code needs domain operations such as saving an order or finding it by ID. The application works with an `OrderRepository` while the factory decides where the data lives.

```bash
python3 01-order-repository/demo.py
```

```python
from api import Order, open_repository

orders = open_repository()  # Or pass a path to use SQLite.
orders.save(Order(101, "shipped"))
print(orders.get(101))
print(orders.get(999))  # None
```

Both implementations interpret `save()` as insert-or-update. Both return `None` for an unknown ID. The demo reopens the SQLite database to show persistence. It uses a temporary directory, so it needs no server or database setup.
