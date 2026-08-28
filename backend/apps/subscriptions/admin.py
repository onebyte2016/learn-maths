from django.contrib import admin

from .models import Payment, Plan, Subscription


@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = ("name", "class_level", "price_naira", "duration_days", "is_active")
    list_filter = ("is_active", "class_level")


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ("student", "plan", "status", "start_date", "end_date")
    list_filter = ("status", "plan")
    search_fields = ("student__email",)


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("reference", "student", "plan", "amount_naira", "status", "channel", "created_at")
    list_filter = ("status", "channel")
    search_fields = ("reference", "student__email")
    readonly_fields = ("raw_response",)
