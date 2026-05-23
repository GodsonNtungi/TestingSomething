from django.urls import path

from .views import CreateAdView, HealthView

urlpatterns = [
    path("health/", HealthView.as_view()),
    path("create-ad/", CreateAdView.as_view()),
]
