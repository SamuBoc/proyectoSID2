"""Rutas raíz de UniPlan."""

from django.contrib import admin
from django.urls import include, path

from accounts.views import home_redirect

urlpatterns = [
    path("", home_redirect, name="home"),
    path("admin/", admin.site.urls),
    path("auth/", include("accounts.urls")),
    path("", include("events.urls")),
]
