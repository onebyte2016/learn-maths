import uuid

from django.db import models


class LiveClass(models.Model):
    class Status(models.TextChoices):
        SCHEDULED = "scheduled", "Scheduled"
        LIVE = "live", "Live now"
        ENDED = "ended", "Ended"
        CANCELLED = "cancelled", "Cancelled"

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    class_level = models.ForeignKey(
        "curriculum.ClassLevel", null=True, blank=True, on_delete=models.SET_NULL, related_name="live_classes"
    )
    topic = models.ForeignKey(
        "curriculum.Topic", null=True, blank=True, on_delete=models.SET_NULL, related_name="live_classes"
    )

    room_name = models.SlugField(max_length=80, unique=True, blank=True)
    scheduled_start = models.DateTimeField()
    scheduled_end = models.DateTimeField()
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.SCHEDULED)

    # Populated after the class ends (uploaded by admin, or automatically if
    # a self-hosted Jitsi + Jibri recording pipeline is wired up later).
    recording_url = models.URLField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-scheduled_start"]

    def save(self, *args, **kwargs):
        if not self.room_name:
            self.room_name = f"mathclass-{uuid.uuid4().hex[:12]}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} ({self.scheduled_start:%Y-%m-%d %H:%M})"
