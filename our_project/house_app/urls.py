from django.conf import settings
from django.conf.urls.static import static
from django.conf.urls.i18n import i18n_patterns
from django.contrib import admin
from django.urls import include, path, re_path
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework import permissions
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView,
)



schema_view = get_schema_view(
    openapi.Info(
        title="AirBNB Rental API",
        default_version="v1",
        description="REST API для сервиса аренды жилья (хосты, гости, бронирования, отзывы, переводы).",
    ),
    public=True,
    permission_classes=[permissions.AllowAny],
)

router = DefaultRouter()


api_v1_patterns = [
    path("", include(router.urls)),
    # Auth & JWT (агайдын видеосундагыдай SimpleJWT + refresh + ТЗ эндпоинттери)
    path("auth/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("auth/token/verify/", TokenVerifyView.as_view(), name="token_verify"),

]

urlpatterns = [
    path("admin/", admin.site.urls),

    re_path(
        r"^swagger(?P<format>\.json|\.yaml)$",
        schema_view.without_ui(cache_timeout=0),
        name="schema-json",
    ),
    path(
        "swagger/",
        schema_view.with_ui("swagger", cache_timeout=0),
        name="schema-swagger-ui",
    ),
    path(
        "redoc/",
        schema_view.with_ui("redoc", cache_timeout=0),
        name="schema-redoc",
    ),
]

urlpatterns += i18n_patterns(
    path("api/v1/", include(api_v1_patterns)),
    prefix_default_language=False,
)

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)