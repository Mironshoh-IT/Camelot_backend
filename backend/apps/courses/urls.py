from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import CategoryViewSet, CourseViewSet

router = DefaultRouter()
router.register(r"", CourseViewSet, basename="course")
router.register(r"categories", CategoryViewSet, basename="course-category")

urlpatterns = [
    path("", include(router.urls)),
]
