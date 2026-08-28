from django.contrib import admin

from .models import LiveClass


@admin.register(LiveClass)
class LiveClassAdmin(admin.ModelAdmin):
    list_display = ("title", "class_level", "topic", "scheduled_start", "scheduled_end", "status", "room_name")
    list_filter = ("status", "class_level")
    search_fields = ("title", "room_name")
    readonly_fields = ("room_name",)
