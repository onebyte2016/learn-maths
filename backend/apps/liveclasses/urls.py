from django.urls import path

from .views import JoinLiveClassView, LiveClassDetailView, LiveClassListView

urlpatterns = [
    path("", LiveClassListView.as_view(), name="liveclass-list"),
    path("<int:pk>/", LiveClassDetailView.as_view(), name="liveclass-detail"),
    path("<int:pk>/join/", JoinLiveClassView.as_view(), name="liveclass-join"),
]
