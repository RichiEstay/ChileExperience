from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path
from django.views.generic.base import RedirectView
from core import views

urlpatterns = [
    path("api/", include("core.api_urls")),
    path("", RedirectView.as_view(url="/home/", permanent=False)),
    path("admin/", admin.site.urls),
    path("home/", views.home, name="home"),
    path("catalogo/", views.catalogo, name="catalogo"),
    path("experiencias/<int:pk>/", views.detalle_experiencia, name="detalle_experiencia"),
    path("experiencias/<int:pk>/reservar/", views.crear_reserva, name="crear_reserva"),
    path("mis-reservas/", views.mis_reservas, name="mis_reservas"),
    path("reservas/<int:pk>/cancelar/", views.cancelar_reserva, name="cancelar_reserva"),
    path("login/", auth_views.LoginView.as_view(template_name="core/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
]