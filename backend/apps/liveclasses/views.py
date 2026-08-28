from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.subscriptions.permissions import HasActiveSubscription

from .models import LiveClass
from .serializers import JoinInfoSerializer, LiveClassSerializer
from .services import build_join_info


class LiveClassListView(generics.ListAPIView):
    """Public: the class schedule is visible to everyone (it's part of the marketing pitch)."""

    serializer_class = LiveClassSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        qs = LiveClass.objects.all()
        class_level_id = self.request.query_params.get("class_level")
        status_ = self.request.query_params.get("status")
        if class_level_id:
            qs = qs.filter(class_level_id=class_level_id)
        if status_:
            qs = qs.filter(status=status_)
        return qs


class LiveClassDetailView(generics.RetrieveAPIView):
    queryset = LiveClass.objects.all()
    serializer_class = LiveClassSerializer
    permission_classes = [permissions.AllowAny]


class JoinLiveClassView(APIView):
    """POST /api/live-classes/<id>/join/ -> Jitsi room + (optional) signed JWT. Requires subscription."""

    permission_classes = [permissions.IsAuthenticated, HasActiveSubscription]

    def post(self, request, pk):
        live_class = get_object_or_404(LiveClass, id=pk)
        info = build_join_info(live_class, request.user)
        return Response(JoinInfoSerializer(info).data)
