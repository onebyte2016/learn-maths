from django.contrib import admin

from .models import Lesson, LessonNote, LessonProgress


class LessonNoteInline(admin.TabularInline):
    model = LessonNote
    extra = 1


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ("title", "topic", "order", "duration_seconds", "is_published", "cloudflare_video_uid")
    list_filter = ("topic__term__class_level", "is_published")
    search_fields = ("title", "cloudflare_video_uid")
    inlines = [LessonNoteInline]


@admin.register(LessonProgress)
class LessonProgressAdmin(admin.ModelAdmin):
    list_display = ("student", "lesson", "watched_seconds", "completed", "last_watched_at")
    list_filter = ("completed",)
    search_fields = ("student__email", "lesson__title")
