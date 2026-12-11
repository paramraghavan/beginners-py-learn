# 02 · Notification gateway and dependency injection

Use a gateway when business logic calls a separate service such as email, SMS, or a file outbox. `ShippingService` formats the shipping message and asks a `Notifier` to deliver or queue it. The caller supplies the notifier.

```bash
python3 02-notification-gateway/demo.py
```

```python
from api import ShippingService, open_notifier

service = ShippingService(open_notifier())
service.notify_shipment("ana@example.com", 101)
```

The public factory can print messages or write a JSON Lines outbox. An outbox is a local queue for this demonstration. The demo also injects a `RecordingNotifier` and asserts that the service produced exactly one expected message. This is dependency injection because the service receives the dependency in its constructor.
