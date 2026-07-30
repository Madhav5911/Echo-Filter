from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ReviewViewSet, dataset_summary

router = DefaultRouter()
router.register(r"reviews", ReviewViewSet, basename="review")

urlpatterns = [
    path("summary/", dataset_summary, name="dataset-summary"),
    path("", include(router.urls)),
]
