from rest_framework import serializers

from .models import Lesson, LessonNote, LessonProgress


class LessonNoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = LessonNote
        fields = ["id", "title", "file", "uploaded_at"]


class LessonListSerializer(serializers.ModelSerializer):
    """Used for browsing (no playback URL yet -- that requires an active subscription)."""

    class Meta:
        model = Lesson
        fields = ["id", "topic", "title", "description", "thumbnail_url", "duration_seconds", "order"]


class LessonDetailSerializer(serializers.ModelSerializer):
    notes = LessonNoteSerializer(many=True, read_only=True)
    playback_url = serializers.SerializerMethodField()

    class Meta:
        model = Lesson
        fields = [
            "id", "topic", "title", "description", "thumbnail_url",
            "duration_seconds", "order", "notes", "playback_url",
        ]

    def get_playback_url(self, obj):
        from .services import get_playback_url

        if not obj.cloudflare_video_uid:
            return None
        return get_playback_url(obj.cloudflare_video_uid)


class LessonProgressSerializer(serializers.ModelSerializer):
    class Meta:
        model = LessonProgress
        fields = ["id", "lesson", "watched_seconds", "completed", "last_watched_at"]
        read_only_fields = ["id", "last_watched_at"]
