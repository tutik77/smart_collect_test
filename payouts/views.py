from typing import Any
from rest_framework import viewsets, status
from rest_framework.request import Request
from rest_framework.response import Response
from .models import Payout
from .serializers import PayoutSerializer, PayoutStatusSerializer
from .tasks import process_payout


class PayoutViewSet(viewsets.ModelViewSet):
    queryset = Payout.objects.all().order_by("-created_at")
    serializer_class = PayoutSerializer

    def get_serializer_class(self) -> type[PayoutSerializer] | type[PayoutStatusSerializer]:
        if self.action == "partial_update":
            return PayoutStatusSerializer
        return PayoutSerializer

    def create(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        payout = serializer.save()
        process_payout.delay(str(payout.id))
        headers = self.get_success_headers(serializer.data)
        return Response(
            PayoutSerializer(payout).data,
            status=status.HTTP_201_CREATED,
            headers=headers,
        )

    def partial_update(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        instance = self.get_object()
        serializer_class = self.get_serializer_class()
        serializer = serializer_class(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(PayoutSerializer(instance).data)



