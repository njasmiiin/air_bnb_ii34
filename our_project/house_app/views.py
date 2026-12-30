from django.contrib.auth import get_user_model
from django.db.models import Avg, Q
from rest_framework import generics, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from .permissions import (
    IsBookingParticipantOrReviewAuthor,
    IsGuest,
    IsHost,
    IsOwnerOrAdmin,
)
from .filters import PropertyFilter
from .models import Amenity, Booking, Property, Review
from .serializers import (
    AmenitySerializer,
    BookingSerializer,
    LoginSerializer,
    PropertySerializer,
    ReviewSerializer,
    UserRegisterSerializer,
    UserSerializer,
)

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = UserRegisterSerializer


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        refresh = RefreshToken.for_user(user)
        return Response(
            {
                "user": UserSerializer(user).data,
                "access": str(refresh.access_token),
                "refresh": str(refresh),
            },
            status=status.HTTP_200_OK,
        )


class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get("refresh")
        if not refresh_token:
            return Response(
                {"detail": "Refresh токен көрсөтүлгөн жок."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
        except TokenError:
            return Response(
                {"detail": "Жараксыз токен."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response({"detail": "Ийгиликтүү чыктыңыз."}, status=status.HTTP_200_OK)


class AuthUserView(generics.RetrieveUpdateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = UserSerializer

    def get_object(self):
        return self.request.user


class UserViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsOwnerOrAdmin]


class AmenityViewSet(viewsets.ModelViewSet):
    queryset = Amenity.objects.all()
    serializer_class = AmenitySerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]


class PropertyViewSet(viewsets.ModelViewSet):
    serializer_class = PropertySerializer
    filterset_class = PropertyFilter
    search_fields = ["title", "description", "city", "address"]
    ordering_fields = ["price_per_night", "created_at", "avg_rating"]
    ordering = ["-created_at"]

    def get_queryset(self):
        qs = Property.objects.select_related("owner").prefetch_related(
            "amenities", "images"
        ).annotate(avg_rating=Avg("reviews__rating"))
        user = self.request.user
        if user.is_authenticated and (user.role == User.Role.ADMIN or user.is_superuser):
            return qs
        if user.is_authenticated and user.role == User.Role.HOST:
            return qs.filter(Q(is_active=True, is_approved=True) | Q(owner=user))
        return qs.filter(is_active=True, is_approved=True)

    def get_permissions(self):
        if self.action == "create":
            return [IsHost()]
        if self.action in ["update", "partial_update", "destroy", "approve"]:
            return [IsOwnerOrAdmin()]
        return [permissions.AllowAny()]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        if request.user.role != User.Role.ADMIN and not request.user.is_superuser:
            return Response(status=status.HTTP_403_FORBIDDEN)
        prop = self.get_object()
        prop.is_approved = True
        prop.save(update_fields=["is_approved"])
        return Response({"status": "approved"}, status=status.HTTP_200_OK)


class BookingViewSet(viewsets.ModelViewSet):
    serializer_class = BookingSerializer

    def get_queryset(self):
        user = self.request.user
        qs = Booking.objects.select_related("property", "property__owner", "guest")
        if user.role == User.Role.ADMIN or user.is_superuser:
            return qs
        if user.role == User.Role.HOST:
            return qs.filter(property__owner=user)
        return qs.filter(guest=user)

    def get_permissions(self):
        if self.action == "create":
            return [IsGuest()]
        return [IsBookingParticipantOrReviewAuthor()]

    def perform_create(self, serializer):
        serializer.save(guest=self.request.user)


class ReviewViewSet(viewsets.ModelViewSet):
    serializer_class = ReviewSerializer

    def get_queryset(self):
        qs = Review.objects.select_related("property", "guest")
        property_id = self.request.query_params.get("property")
        if property_id:
            qs = qs.filter(property_id=property_id)
        return qs

    def get_permissions(self):
        if self.action == "create":
            return [IsGuest()]
        if self.action in ["update", "partial_update", "destroy"]:
            return [IsBookingParticipantOrReviewAuthor()]
        return [permissions.IsAuthenticatedOrReadOnly()]

    def perform_create(self, serializer):
        serializer.save(guest=self.request.user)