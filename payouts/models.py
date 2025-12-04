import uuid
from decimal import Decimal
from django.db import models
from .enums import PayoutStatus, Currency


class Payout(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(
        max_length=3,
        choices=[(c.value, c.value) for c in Currency],
    )
    recipient_name = models.CharField(max_length=255)
    recipient_account = models.CharField(max_length=64)
    status = models.CharField(
        max_length=32,
        choices=[(s.value, s.value) for s in PayoutStatus],
        default=PayoutStatus.CREATED.value,
    )
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def is_finished(self) -> bool:
        return self.status in {PayoutStatus.COMPLETED.value, PayoutStatus.FAILED.value}

    def can_transition_to(self, target_status: str) -> bool:
        transitions = {
            PayoutStatus.CREATED.value: {
                PayoutStatus.PROCESSING.value,
                PayoutStatus.FAILED.value,
            },
            PayoutStatus.PROCESSING.value: {
                PayoutStatus.COMPLETED.value,
                PayoutStatus.FAILED.value,
            },
            PayoutStatus.COMPLETED.value: set(),
            PayoutStatus.FAILED.value: set(),
        }
        return target_status in transitions[self.status]

    def set_status(self, target_status: str) -> None:
        if not self.can_transition_to(target_status):
            raise ValueError("Invalid payout status transition")
        self.status = target_status

    def set_amount(self, amount: Decimal) -> None:
        if amount <= Decimal("0"):
            raise ValueError("Amount must be positive")
        self.amount = amount



