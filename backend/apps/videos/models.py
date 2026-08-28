from django.db import models


class Lesson(models.Model):
    """A single video lesson within a topic, streamed via Cloudflare Stream."""

    topic = models.ForeignKey(
        "curriculum.Topic", on_delete=models.CASCADE, related_name="lessons"
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    # Cloudflare Stream video UID returned after upload. Playback is done via
    # a short-lived signed URL generated on request (see services.py) so raw
    # video files are never exposed / easily downloadable.
    cloudflare_video_uid = models.CharField(max_length=64, blank=True)
    thumbnail_url = models.URLField(blank=True)
    duration_seconds = models.PositiveIntegerField(default=0)

    order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["topic", "order"]

    def __str__(self):
        return f"{self.topic} - {self.title}"


class LessonNote(models.Model):
    """A downloadable worksheet/notes file attached to a lesson."""

    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="notes")
    title = models.CharField(max_length=200)
    file = models.FileField(upload_to="lesson_notes/%Y/%m/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class LessonProgress(models.Model):
    """Tracks how far a student has gotten through a lesson (for the performance dashboard)."""

    student = models.ForeignKey(
        "accounts.User", on_delete=models.CASCADE, related_name="lesson_progress"
    )
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="progress_entries")
    watched_seconds = models.PositiveIntegerField(default=0)
    completed = models.BooleanField(default=False)
    last_watched_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("student", "lesson")

    def __str__(self):
        return f"{self.student} - {self.lesson} ({'done' if self.completed else 'in progress'})"
