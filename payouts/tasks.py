from time import sleep
from celery import shared_task
from django.db import transaction
from .models import Payout
from .enums import PayoutStatus


@shared_task
def process_payout(payout_id: str) -> None:
    sleep(2)
    with transaction.atomic():
        payout = Payout.objects.select_for_update().get(id=payout_id)
        if payout.is_finished:
            return
        payout.set_status(PayoutStatus.PROCESSING.value)
        payout.save(update_fields=["status", "updated_at"])
    sleep(1)
    with transaction.atomic():
        payout = Payout.objects.select_for_update().get(id=payout_id)
        if payout.amount > 0:
            payout.set_status(PayoutStatus.COMPLETED.value)
        else:
            payout.set_status(PayoutStatus.FAILED.value)
        payout.save(update_fields=["status", "updated_at"])



