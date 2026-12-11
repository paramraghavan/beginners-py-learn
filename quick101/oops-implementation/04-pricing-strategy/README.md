# 04 · Pluggable business rules with Strategy

Use a strategy when one operation must choose among several algorithms or policies. The factory selects the pricing rule, and the public `price()` function validates the subtotal and rounds the result.

```bash
python3 04-pricing-strategy/demo.py
```

```python
from decimal import Decimal

from api import get_rule, price

total = price(Decimal("100.05"), get_rule("member"))
print(total)  # 90.05
```

Standard customers pay full price. Members get a 10% discount. Both paths use the same cent-rounding rule. A caller can also provide a subclass of `PricingRule` to add a policy whose behavior follows the documented contract.
