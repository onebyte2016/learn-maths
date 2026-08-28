from django.urls import path

from .views import (
    AttemptDetailView,
    FinalizeAttemptView,
    MyAttemptsListView,
    QuizListView,
    StartAttemptView,
    SubmitAnswerView,
)

urlpatterns = [
    path("", QuizListView.as_view(), name="quiz-list"),
    path("<int:quiz_id>/start/", StartAttemptView.as_view(), name="quiz-start"),
    path("attempts/mine/", MyAttemptsListView.as_view(), name="attempt-list-mine"),
    path("attempts/<int:pk>/", AttemptDetailView.as_view(), name="attempt-detail"),
    path("attempts/<int:attempt_id>/answer/", SubmitAnswerView.as_view(), name="attempt-answer"),
    path("attempts/<int:attempt_id>/submit/", FinalizeAttemptView.as_view(), name="attempt-submit"),
]
