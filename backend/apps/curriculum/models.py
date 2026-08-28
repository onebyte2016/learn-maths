from django.db import models
from django.utils.text import slugify


class ClassLevel(models.Model):
    """A student level/cohort, e.g. SS1, SS2, SS3, or a JAMB prep track."""

    name = models.CharField(max_length=50, unique=True)  # e.g. "SS2", "JAMB Prep"
    slug = models.SlugField(max_length=60, unique=True, blank=True)
    order = models.PositiveIntegerField(default=0, help_text="Controls display order.")
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["order", "name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Term(models.Model):
    """First/Second/Third term within a class level."""

    class_level = models.ForeignKey(ClassLevel, on_delete=models.CASCADE, related_name="terms")
    name = models.CharField(max_length=50)  # e.g. "First Term"
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["class_level__order", "order"]
        unique_together = ("class_level", "name")

    def __str__(self):
        return f"{self.class_level.name} - {self.name}"


class Topic(models.Model):
    """A single math topic within a term, e.g. 'Quadratic Equations'."""

    term = models.ForeignKey(Term, on_delete=models.CASCADE, related_name="topics")
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, blank=True)
    summary = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["term__class_level__order", "term__order", "order"]
        unique_together = ("term", "slug")

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.term} - {self.title}"
