from decimal import Decimal
from typing import Any
from rest_framework import serializers
from .models import Payout
from .enums import Currency, PayoutStatus
from .services import PayoutService


class PayoutSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payout
        fields = [
            "id",
            "amount",
            "currency",
            "recipient_name",
            "recipient_account",
            "status",
            "description",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "status", "created_at", "updated_at"]

    def validate_amount(self, value: Decimal) -> Decimal:
        if value <= Decimal("0"):
            raise serializers.ValidationError("Amount must be positive")
        return value

    def validate_currency(self, value: str) -> str:
        if value not in {c.value for c in Currency}:
            raise serializers.ValidationError("Unsupported currency")
        return value

    def create(self, validated_data: dict[str, Any]) -> Payout:
        service = PayoutService()
        return service.create_payout(validated_data)


class PayoutStatusSerializer(serializers.ModelSerializer):
    status = serializers.ChoiceField(choices=[s.value for s in PayoutStatus])

    class Meta:
        model = Payout
        fields = ["status"]

    def validate_status(self, value: str) -> str:
        payout = self.instance
        if payout is None:
            raise serializers.ValidationError("Payout is required")
        if not payout.can_transition_to(value):
            raise serializers.ValidationError("Invalid status transition")
        return value



