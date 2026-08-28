from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.subscriptions.permissions import HasActiveSubscription

from .models import Quiz, QuizAttempt
from .serializers import (
    AttemptResultSerializer,
    QuizAttemptSerializer,
    QuizDetailSerializer,
    QuizListSerializer,
    SubmitAnswerSerializer,
)
from .services import finalize_attempt, record_answer, start_attempt


class QuizListView(generics.ListAPIView):
    """Public: browse what quizzes/mock exams exist (titles only, no questions)."""

    serializer_class = QuizListSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        qs = Quiz.objects.filter(is_published=True)
        topic_id = self.request.query_params.get("topic")
        quiz_type = self.request.query_params.get("type")
        class_level_id = self.request.query_params.get("class_level")
        exam_board = self.request.query_params.get("exam_board")
        if topic_id:
            qs = qs.filter(topic_id=topic_id)
        if quiz_type:
            qs = qs.filter(quiz_type=quiz_type)
        if class_level_id:
            qs = qs.filter(class_level_id=class_level_id)
        if exam_board:
            qs = qs.filter(exam_board=exam_board)
        return qs


class StartAttemptView(APIView):
    """POST /api/quizzes/<quiz_id>/start/ -> creates a QuizAttempt and returns the questions."""

    permission_classes = [permissions.IsAuthenticated, HasActiveSubscription]

    def post(self, request, quiz_id):
        quiz = get_object_or_404(Quiz, id=quiz_id, is_published=True)

        # Reuse an in-progress attempt instead of letting a student rack up
        # infinite attempts by refreshing the page.
        attempt = QuizAttempt.objects.filter(
            student=request.user, quiz=quiz, submitted_at__isnull=True
        ).first()
        if not attempt or attempt.is_expired:
            if attempt and attempt.is_expired:
                finalize_attempt(attempt)
            attempt = start_attempt(request.user, quiz)

        return Response(
            {
                "attempt": QuizAttemptSerializer(attempt).data,
                "quiz": QuizDetailSerializer(quiz).data,
            },
            status=status.HTTP_201_CREATED,
        )


class SubmitAnswerView(APIView):
    """POST /api/quizzes/attempts/<attempt_id>/answer/ {question_id, choice_id}."""

    permission_classes = [permissions.IsAuthenticated, HasActiveSubscription]

    def post(self, request, attempt_id):
        attempt = get_object_or_404(QuizAttempt, id=attempt_id, student=request.user)
        serializer = SubmitAnswerSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            answer = record_answer(
                attempt,
                serializer.validated_data["question_id"],
                serializer.validated_data["choice_id"],
            )
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        return Response({"question_id": answer.question_id, "is_correct": answer.is_correct})


class FinalizeAttemptView(APIView):
    """POST /api/quizzes/attempts/<attempt_id>/submit/ -> grades and locks the attempt."""

    permission_classes = [permissions.IsAuthenticated, HasActiveSubscription]

    def post(self, request, attempt_id):
        attempt = get_object_or_404(QuizAttempt, id=attempt_id, student=request.user)
        attempt = finalize_attempt(attempt)
        return Response(AttemptResultSerializer(attempt).data)


class MyAttemptsListView(generics.ListAPIView):
    serializer_class = QuizAttemptSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return QuizAttempt.objects.filter(student=self.request.user).select_related("quiz")


class AttemptDetailView(generics.RetrieveAPIView):
    serializer_class = AttemptResultSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return QuizAttempt.objects.filter(student=self.request.user)
