from django.contrib.auth.models import AbstractUser
from django.db import models

from .managers import UserManager


class User(AbstractUser):
    """
    Custom user model, authenticated by email.

    Three roles cover everyone who touches the platform:
    - student: browses lessons, takes quizzes/mock exams, joins live classes
    - parent: read-only view of a linked child's progress
    - admin: teacher/owner + staff who run the platform (curriculum, live
      classes, subscribers) via the Django admin dashboard
    """

    class Role(models.TextChoices):
        STUDENT = "student", "Student"
        PARENT = "parent", "Parent"
        ADMIN = "admin", "Admin/Teacher"

    class ExamGoal(models.TextChoices):
        WAEC = "waec", "WAEC"
        NECO = "neco", "NECO"
        JAMB = "jamb", "JAMB"
        NONE = "none", "Not decided yet"

    username = models.CharField(max_length=150, unique=False, blank=True)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=10, choices=Role.choices, default=Role.STUDENT)
    phone_number = models.CharField(max_length=20, blank=True)

    # Student-specific fields (blank for parent/admin accounts)
    class_level = models.ForeignKey(
        "curriculum.ClassLevel",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="students",
    )
    exam_goal = models.CharField(max_length=10, choices=ExamGoal.choices, default=ExamGoal.NONE)
    exam_goal_year = models.PositiveIntegerField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = UserManager()

    def __str__(self):
        return f"{self.get_full_name() or self.email} ({self.role})"

    @property
    def is_student(self):
        return self.role == self.Role.STUDENT

    @property
    def is_parent(self):
        return self.role == self.Role.PARENT


class ParentChildLink(models.Model):
    """Links a parent account to a student account so the parent can view progress."""

    parent = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="children_links",
        limit_choices_to={"role": User.Role.PARENT},
    )
    student = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="parent_links",
        limit_choices_to={"role": User.Role.STUDENT},
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("parent", "student")

    def __str__(self):
        return f"{self.parent.email} -> {self.student.email}"
