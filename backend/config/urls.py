"""URL configuration for the Math E-Learning Platform."""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

admin.site.site_header = "Math E-Learning Platform Admin"
admin.site.site_title = "Math E-Learning Admin"
admin.site.index_title = "Curriculum, Live Classes & Subscribers"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include("apps.accounts.urls")),
    path("api/curriculum/", include("apps.curriculum.urls")),
    path("api/lessons/", include("apps.videos.urls")),
    path("api/quizzes/", include("apps.quizzes.urls")),
    path("api/live-classes/", include("apps.liveclasses.urls")),
    path("api/subscriptions/", include("apps.subscriptions.urls")),
    path("api/progress/", include("apps.progress.urls")),
    # API docs
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
