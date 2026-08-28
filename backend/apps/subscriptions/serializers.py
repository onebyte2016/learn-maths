from rest_framework import serializers

from .models import Payment, Plan, Subscription


class PlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plan
        fields = ["id", "name", "class_level", "price_naira", "duration_days", "description"]


class SubscriptionSerializer(serializers.ModelSerializer):
    plan = PlanSerializer(read_only=True)
    is_active = serializers.BooleanField(read_only=True)

    class Meta:
        model = Subscription
        fields = ["id", "plan", "status", "start_date", "end_date", "is_active", "created_at"]


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = [
            "id", "plan", "reference", "amount_naira", "status", "channel",
            "authorization_url", "created_at", "verified_at",
        ]
        read_only_fields = fields


class InitializePaymentSerializer(serializers.Serializer):
    plan_id = serializers.IntegerField()
