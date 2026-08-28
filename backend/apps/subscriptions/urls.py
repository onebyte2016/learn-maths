from django.urls import path

from .views import (
    InitializePaymentView,
    MyPaymentsView,
    MySubscriptionsView,
    PlanListView,
    VerifyPaymentView,
    paystack_webhook,
)

urlpatterns = [
    path("plans/", PlanListView.as_view(), name="plan-list"),
    path("mine/", MySubscriptionsView.as_view(), name="my-subscriptions"),
    path("payments/", MyPaymentsView.as_view(), name="my-payments"),
    path("payments/initialize/", InitializePaymentView.as_view(), name="payment-initialize"),
    path("payments/verify/", VerifyPaymentView.as_view(), name="payment-verify"),
    path("webhook/", paystack_webhook, name="paystack-webhook"),
]
