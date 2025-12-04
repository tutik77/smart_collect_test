from decimal import Decimal
from uuid import UUID
from unittest.mock import patch
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from payouts.models import Payout
from payouts.enums import Currency, PayoutStatus


class PayoutApiTests(APITestCase):
    def test_create_payout_success(self) -> None:
        url = reverse("payout-list")
        data = {
            "amount": "100.50",
            "currency": Currency.RUB.value,
            "recipient_name": "John Doe",
            "recipient_account": "40802810100000000001",
            "description": "Test payout",
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn("id", response.data)
        payout_id = UUID(str(response.data["id"]))
        payout = Payout.objects.get(id=payout_id)
        self.assertEqual(payout.amount, Decimal("100.50"))
        self.assertEqual(payout.currency, Currency.RUB.value)
        self.assertEqual(payout.status, PayoutStatus.CREATED.value)

    @patch("payouts.views.process_payout.delay")
    def test_celery_task_called_on_create(self, mock_delay) -> None:
        url = reverse("payout-list")
        data = {
            "amount": "10.00",
            "currency": Currency.USD.value,
            "recipient_name": "John Doe",
            "recipient_account": "40802810100000000002",
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        payout_id = response.data["id"]
        mock_delay.assert_called_once_with(str(payout_id))

    def test_partial_update_status(self) -> None:
        payout = Payout.objects.create(
            amount=Decimal("50.00"),
            currency=Currency.EUR.value,
            recipient_name="Alice",
            recipient_account="40802810100000000003",
        )
        url = reverse("payout-detail", args=[payout.id])
        response = self.client.patch(
            url,
            {"status": PayoutStatus.PROCESSING.value},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        payout.refresh_from_db()
        self.assertEqual(payout.status, PayoutStatus.PROCESSING.value)

    def test_invalid_amount_validation(self) -> None:
        url = reverse("payout-list")
        data = {
            "amount": "0",
            "currency": Currency.RUB.value,
            "recipient_name": "John Doe",
            "recipient_account": "40802810100000000001",
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("amount", response.data)



