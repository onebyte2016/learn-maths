from django.urls import path

from .views import (
    LessonDetailView,
    LessonListView,
    LessonProgressUpsertView,
    MyLessonProgressListView,
)

urlpatterns = [
    path("", LessonListView.as_view(), name="lesson-list"),
    path("<int:pk>/", LessonDetailView.as_view(), name="lesson-detail"),
    path("progress/", LessonProgressUpsertView.as_view(), name="lesson-progress-upsert"),
    path("progress/mine/", MyLessonProgressListView.as_view(), name="lesson-progress-mine"),
]
