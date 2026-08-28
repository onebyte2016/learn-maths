from django.urls import path

from .views import ChildDashboardView, MyDashboardView

urlpatterns = [
    path("dashboard/", MyDashboardView.as_view(), name="my-dashboard"),
    path("dashboard/<int:student_id>/", ChildDashboardView.as_view(), name="child-dashboard"),
]
