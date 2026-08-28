from rest_framework import viewsets
from rest_framework.permissions import AllowAny

from .models import ClassLevel, Term, Topic
from .serializers import (
    ClassLevelDetailSerializer,
    ClassLevelSerializer,
    TermSerializer,
    TopicSerializer,
)


class ClassLevelViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Public curriculum browsing: class levels -> terms -> topics.
    Students need to see the structure before subscribing; the actual video
    stream URLs (in the videos app) are gated behind an active subscription.
    """

    queryset = ClassLevel.objects.all()
    permission_classes = [AllowAny]
    lookup_field = "slug"

    def get_serializer_class(self):
        if self.action == "retrieve":
            return ClassLevelDetailSerializer
        return ClassLevelSerializer


class TermViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Term.objects.select_related("class_level").prefetch_related("topics")
    serializer_class = TermSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        qs = super().get_queryset()
        class_level_slug = self.request.query_params.get("class_level")
        if class_level_slug:
            qs = qs.filter(class_level__slug=class_level_slug)
        return qs


class TopicViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Topic.objects.filter(is_published=True).select_related("term")
    serializer_class = TopicSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        qs = super().get_queryset()
        term_id = self.request.query_params.get("term")
        if term_id:
            qs = qs.filter(term_id=term_id)
        return qs
