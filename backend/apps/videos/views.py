from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.subscriptions.permissions import HasActiveSubscription

from .models import Lesson, LessonProgress
from .serializers import LessonDetailSerializer, LessonListSerializer, LessonProgressSerializer


class LessonListView(generics.ListAPIView):
    """Public: students can see what lessons exist (title/description) before subscribing."""

    serializer_class = LessonListSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        qs = Lesson.objects.filter(is_published=True).select_related("topic")
        topic_id = self.request.query_params.get("topic")
        if topic_id:
            qs = qs.filter(topic_id=topic_id)
        return qs


class LessonDetailView(generics.RetrieveAPIView):
    """Gated: only an active subscriber gets the signed playback URL + notes."""

    queryset = Lesson.objects.filter(is_published=True)
    serializer_class = LessonDetailSerializer
    permission_classes = [permissions.IsAuthenticated, HasActiveSubscription]


class LessonProgressUpsertView(APIView):
    """POST {lesson, watched_seconds, completed} -- the video player pings this periodically."""

    permission_classes = [permissions.IsAuthenticated, HasActiveSubscription]

    def post(self, request):
        serializer = LessonProgressSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        lesson = serializer.validated_data["lesson"]
        obj, _ = LessonProgress.objects.update_or_create(
            student=request.user,
            lesson=lesson,
            defaults={
                "watched_seconds": serializer.validated_data.get("watched_seconds", 0),
                "completed": serializer.validated_data.get("completed", False),
            },
        )
        return Response(LessonProgressSerializer(obj).data)


class MyLessonProgressListView(generics.ListAPIView):
    serializer_class = LessonProgressSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return LessonProgress.objects.filter(student=self.request.user).select_related("lesson")
