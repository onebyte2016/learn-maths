import hashlib
import hmac
import json

from django.conf import settings
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Payment, Plan, Subscription
from .serializers import (
    InitializePaymentSerializer,
    PaymentSerializer,
    PlanSerializer,
    SubscriptionSerializer,
)
from .services import initialize_payment, verify_payment


class PlanListView(generics.ListAPIView):
    queryset = Plan.objects.filter(is_active=True)
    serializer_class = PlanSerializer
    permission_classes = [permissions.AllowAny]


class MySubscriptionsView(generics.ListAPIView):
    serializer_class = SubscriptionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Subscription.objects.filter(student=self.request.user).select_related("plan")


class MyPaymentsView(generics.ListAPIView):
    serializer_class = PaymentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Payment.objects.filter(student=self.request.user).select_related("plan")


class InitializePaymentView(APIView):
    """POST {plan_id} -> {authorization_url, reference} to redirect the student to Paystack checkout."""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = InitializePaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            plan = Plan.objects.get(id=serializer.validated_data["plan_id"], is_active=True)
        except Plan.DoesNotExist:
            return Response({"detail": "Plan not found."}, status=status.HTTP_404_NOT_FOUND)

        payment = initialize_payment(request.user, plan)
        return Response(
            {"authorization_url": payment.authorization_url, "reference": payment.reference},
            status=status.HTTP_201_CREATED,
        )


class VerifyPaymentView(APIView):
    """GET ?reference=... -- called by the frontend when Paystack redirects the student back."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        reference = request.query_params.get("reference")
        if not reference:
            return Response({"detail": "reference is required."}, status=status.HTTP_400_BAD_REQUEST)
        payment = verify_payment(reference)
        return Response(PaymentSerializer(payment).data)


@csrf_exempt
def paystack_webhook(request):
    """
    Source of truth for payment confirmation (independent of whether the
    student's browser makes it back to /subscription/verify).
    Configure this URL in the Paystack dashboard: /api/subscriptions/webhook/
    """
    if request.method != "POST":
        return HttpResponse(status=405)

    signature = request.headers.get("x-paystack-signature", "")
    expected = hmac.new(
        settings.PAYSTACK_SECRET_KEY.encode("utf-8"), request.body, hashlib.sha512
    ).hexdigest()
    if not hmac.compare_digest(signature, expected):
        return HttpResponse(status=401)

    event = json.loads(request.body)
    if event.get("event") == "charge.success":
        reference = event["data"]["reference"]
        try:
            verify_payment(reference)
        except Payment.DoesNotExist:
            pass

    return HttpResponse(status=200)
