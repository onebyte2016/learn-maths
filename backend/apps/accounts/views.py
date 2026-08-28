from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import ParentChildLink, User
from .serializers import (
    EmailTokenObtainPairSerializer,
    ParentChildLinkSerializer,
    RegisterSerializer,
    UserSerializer,
)


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class LoginView(TokenObtainPairView):
    """POST {email, password} -> {access, refresh, user}."""

    serializer_class = EmailTokenObtainPairSerializer
    permission_classes = [permissions.AllowAny]


class MeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)

    def patch(self, request):
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class ParentChildLinkListCreateView(generics.ListCreateAPIView):
    """Parent links a child by the student's email; parent then sees the child's progress."""

    serializer_class = ParentChildLinkSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return ParentChildLink.objects.filter(parent=self.request.user).select_related("student")
