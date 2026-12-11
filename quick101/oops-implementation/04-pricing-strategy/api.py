from abc import ABC, abstractmethod
from decimal import Decimal, ROUND_HALF_UP

__all__ = ["PricingRule", "price", "get_rule"]


class PricingRule(ABC):
    @abstractmethod
    def discounted_subtotal(self, subtotal: Decimal) -> Decimal:
        """Return the unrounded subtotal after the discount."""


def price(subtotal: Decimal, rule: PricingRule) -> Decimal:
    """Apply a pricing rule and round the final amount to cents."""
    if not subtotal.is_finite() or subtotal < 0:
        raise ValueError("Subtotal must be a finite, nonnegative amount.")
    return rule.discounted_subtotal(subtotal).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def get_rule(customer_type: str) -> PricingRule:
    from _implementation import _MemberRule, _StandardRule

    if customer_type == "standard":
        return _StandardRule()
    if customer_type == "member":
        return _MemberRule()
    raise ValueError(f"Unknown customer type: {customer_type!r}")
