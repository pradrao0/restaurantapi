from django.contrib import admin
from django.urls import path, include

from rest_framework import permissions

from drf_yasg.views import get_schema_view
from drf_yasg import openapi


schema_view = get_schema_view(
    openapi.Info(
        title="Restaurant API",
        default_version="v1",
        description="Food Ordering Backend API",
    ),

    public=True,

    permission_classes=[permissions.AllowAny],
)


urlpatterns = [

    path(
        "admin/",
        admin.site.urls
    ),

    path(
        "api/",
        include("app.urls")
    ),

    # authentication
    path(
        "auth/",
        include("djoser.urls")
    ),

    path(
        "auth/",
        include("djoser.urls.jwt")
    ),

    # api docs
    path(
        "swagger/",
        schema_view.with_ui(
            "swagger",
            cache_timeout=0
        ),
        name="swagger"
    ),

    path(
        "redoc/",
        schema_view.with_ui(
            "redoc",
            cache_timeout=0
        ),
        name="redoc"
    ),
]