from django.urls import path
from .api_views import ExperienciaAPI


urlpatterns = [
    path(
        "experiencias/",
        ExperienciaAPI.as_view(),
        name="api_experiencias",
    ),
    path(
        "experiencias/<int:pk>/",
        ExperienciaAPI.as_view(),
        name="api_experiencia_detalle",
    ),
]
