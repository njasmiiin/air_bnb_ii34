from django.conf import settings
from django.conf.urls.i18n import i18n_patterns
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path, re_path
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework import permissions
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from house_app.views import (
    AmenityViewSet,
    AuthUserView,
    BookingViewSet,
    LoginView,
    LogoutView,
    PropertyViewSet,
    RegisterView,
    ReviewViewSet,
    UserViewSet,
)

schema_view = get_schema_view(
    openapi.Info(
        title="AirBNB Rental API",
        default_version="v1",
        description="REST API для сервиса аренды жилья",
    ),
    public=True,
    permission_classes=[permissions.AllowAny],
)

router = DefaultRouter()
router.register(r"users", UserViewSet, basename="users")
router.register(r"properties", PropertyViewSet, basename="properties")
router.register(r"bookings", BookingViewSet, basename="bookings")
router.register(r"reviews", ReviewViewSet, basename="reviews")
router.register(r"amenities", AmenityViewSet, basename="amenities")

api_v1_patterns = [
    path("", include(router.urls)),
    path("auth/register/", RegisterView.as_view(), name="auth_register"),
    path("auth/login/", LoginView.as_view(), name="auth_login"),
    path("auth/logout/", LogoutView.as_view(), name="auth_logout"),
    path("auth/user/", AuthUserView.as_view(), name="auth_user"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
]


urlpatterns = [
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
    path(
        "docs/",
        schema_view.with_ui("swagger", cache_timeout=0),
        name="schema-docs",
    ),
]

urlpatterns += i18n_patterns(
    path("admin/", admin.site.urls),
    path("accounts/", include("allauth.urls")),
    path("api/v1/", include(api_v1_patterns)),
)

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)