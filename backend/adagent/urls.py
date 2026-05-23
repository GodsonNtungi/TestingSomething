from django.urls import include, path, re_path

from .views import spa

urlpatterns = [
    path("api/", include("ads.urls")),
    re_path(r"^.*$", spa),
]
