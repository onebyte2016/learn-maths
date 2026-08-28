from django.shortcuts import get_object_or_404
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import ParentChildLink, User

from .serializers import DashboardSerializer
from .services import build_dashboard


class MyDashboardView(APIView):
    """GET /api/progress/dashboard/ -- the logged-in student's own performance dashboard."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        data = build_dashboard(request.user)
        return Response(DashboardSerializer(data).data)


class ChildDashboardView(APIView):
    """GET /api/progress/dashboard/<student_id>/ -- a parent viewing a linked child's progress."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, student_id):
        student = get_object_or_404(User, id=student_id, role=User.Role.STUDENT)

        is_linked_parent = ParentChildLink.objects.filter(
            parent=request.user, student=student
        ).exists()
        is_admin = request.user.role == User.Role.ADMIN
        if not (is_linked_parent or is_admin):
            return Response({"detail": "Not authorized to view this student's progress."}, status=403)

        data = build_dashboard(student)
        return Response(DashboardSerializer(data).data)
