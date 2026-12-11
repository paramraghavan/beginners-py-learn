from decimal import Decimal

from api import get_rule, price


if __name__ == "__main__":
    for customer_type in ("standard", "member"):
        total = price(Decimal("100.05"), get_rule(customer_type))
        print(f"{customer_type}: {total}")
