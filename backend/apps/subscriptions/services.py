"""Paystack integration for subscription billing (sandbox-ready: works with test keys)."""

import uuid

import requests
from django.conf import settings
from django.utils import timezone

from .models import Payment, Subscription


def _headers():
    return {
        "Authorization": f"Bearer {settings.PAYSTACK_SECRET_KEY}",
        "Content-Type": "application/json",
    }


def has_active_subscription(user) -> bool:
    """Used by other apps (videos, liveclasses, quizzes) to gate access."""
    if not user or not user.is_authenticated:
        return False
    if user.role == user.Role.ADMIN:
        return True
    return Subscription.objects.filter(
        student=user, status=Subscription.Status.ACTIVE, end_date__gte=timezone.now()
    ).exists()


def initialize_payment(user, plan) -> Payment:
    """
    Creates a pending Payment and asks Paystack for an authorization_url the
    frontend redirects the student to (covers card, bank transfer, and USSD
    -- Paystack's checkout page offers all three automatically).
    """
    reference = f"mathplat-{uuid.uuid4().hex[:20]}"
    amount_kobo = int(plan.price_naira * 100)

    payload = {
        "email": user.email,
        "amount": amount_kobo,
        "reference": reference,
        "callback_url": f"{settings.FRONTEND_URL}/subscription/verify",
        "metadata": {"user_id": user.id, "plan_id": plan.id},
    }
    resp = requests.post(
        f"{settings.PAYSTACK_BASE_URL}/transaction/initialize",
        json=payload,
        headers=_headers(),
        timeout=15,
    )
    resp.raise_for_status()
    data = resp.json()["data"]

    payment = Payment.objects.create(
        student=user,
        plan=plan,
        reference=reference,
        amount_naira=plan.price_naira,
        authorization_url=data["authorization_url"],
    )
    return payment


def verify_payment(reference: str) -> Payment:
    """
    Confirms the transaction with Paystack, and on success creates/extends
    the student's Subscription. Call this from the verify endpoint (student
    redirected back from Paystack) AND from the webhook (source of truth),
    since a browser redirect can be interrupted.
    """
    resp = requests.get(
        f"{settings.PAYSTACK_BASE_URL}/transaction/verify/{reference}",
        headers=_headers(),
        timeout=15,
    )
    resp.raise_for_status()
    data = resp.json()["data"]

    payment = Payment.objects.select_related("plan", "student").get(reference=reference)
    payment.raw_response = data
    payment.channel = data.get("channel", "")

    if data.get("status") == "success" and payment.status != Payment.Status.SUCCESS:
        payment.status = Payment.Status.SUCCESS
        payment.verified_at = timezone.now()

        # Extend an existing active subscription to the same plan, or start a new one.
        existing = Subscription.objects.filter(
            student=payment.student,
            plan=payment.plan,
            status=Subscription.Status.ACTIVE,
            end_date__gte=timezone.now(),
        ).first()

        if existing:
            existing.end_date += timezone.timedelta(days=payment.plan.duration_days)
            existing.save(update_fields=["end_date"])
            subscription = existing
        else:
            subscription = Subscription.objects.create(
                student=payment.student,
                plan=payment.plan,
                status=Subscription.Status.ACTIVE,
                start_date=timezone.now(),
                end_date=timezone.now() + timezone.timedelta(days=payment.plan.duration_days),
            )
        payment.subscription = subscription
    elif data.get("status") != "success":
        payment.status = Payment.Status.FAILED

    payment.save()
    return payment
