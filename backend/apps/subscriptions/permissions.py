from rest_framework.permissions import BasePermission

from .services import has_active_subscription


class HasActiveSubscription(BasePermission):
    """
    Gates access to paid content (video playback, live class join links,
    quiz/mock-exam attempts). Admin/teacher accounts always pass.
    """

    message = "An active subscription is required to access this content."

    def has_permission(self, request, view):
        return has_active_subscription(request.user)
