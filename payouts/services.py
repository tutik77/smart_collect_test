from decimal import Decimal
from typing import Any
from django.db import transaction
from .models import Payout
from .enums import PayoutStatus, Currency


class PayoutService:
    @transaction.atomic
    def create_payout(self, data: dict[str, Any]) -> Payout:
        amount = Decimal(str(data["amount"]))
        payout = Payout(
            amount=amount,
            currency=data["currency"],
            recipient_name=data["recipient_name"],
            recipient_account=data["recipient_account"],
            description=data.get("description", ""),
        )
        payout.set_amount(amount)
        payout.save()
        return payout

    @transaction.atomic
    def update_status(self, payout: Payout, status: str) -> Payout:
        payout.set_status(status)
        payout.save(update_fields=["status", "updated_at"])
        return payout

    def validate_currency(self, currency: str) -> None:
        if currency not in {c.value for c in Currency}:
            raise ValueError("Unsupported currency")

    def validate_amount(self, amount: Decimal) -> None:
        if amount <= Decimal("0"):
            raise ValueError("Amount must be positive")



