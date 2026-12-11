from decimal import Decimal

from api import PricingRule


class _StandardRule(PricingRule):
    def discounted_subtotal(self, subtotal: Decimal) -> Decimal:
        return subtotal


class _MemberRule(PricingRule):
    def discounted_subtotal(self, subtotal: Decimal) -> Decimal:
        return subtotal * Decimal("0.90")
