from rest_framework.routers import DefaultRouter

from .views import ClassLevelViewSet, TermViewSet, TopicViewSet

router = DefaultRouter()
router.register("class-levels", ClassLevelViewSet, basename="classlevel")
router.register("terms", TermViewSet, basename="term")
router.register("topics", TopicViewSet, basename="topic")

urlpatterns = router.urls
