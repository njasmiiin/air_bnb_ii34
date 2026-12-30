from django.contrib.auth import authenticate, get_user_model
from django.utils import timezone
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Amenity, Booking, Image, Property, Review

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email", "role", "phone_number", "avatar"]
        read_only_fields = ["id", "role"]


class UserRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ["id", "username", "email", "password", "role", "phone_number"]
        extra_kwargs = {"role": {"required": False}}

    def validate_role(self, value):
        if value == User.Role.ADMIN:
            raise serializers.ValidationError("Админ ролун каттоодо тандоого болбойт.")
        return value

    def create(self, validated_data):
        role = validated_data.pop("role", User.Role.GUEST)
        password = validated_data.pop("password")
        user = User(**validated_data, role=role)
        user.set_password(password)
        user.save()
        return user

    def to_representation(self, instance):
        refresh = RefreshToken.for_user(instance)
        return {
            "user": UserSerializer(instance).data,
            "access": str(refresh.access_token),
            "refresh": str(refresh),
        }


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        user = authenticate(
            request=self.context.get("request"),
            email=attrs.get("email"),
            password=attrs.get("password"),
        )
        if not user or not user.is_active:
            raise serializers.ValidationError("Неверные учетные данные.")
        attrs["user"] = user
        return attrs


class AmenitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Amenity
        fields = ["id", "name", "icon"]


class PropertyImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Image
        fields = ["id", "image", "is_main", "created_at"]


class ReviewSerializer(serializers.ModelSerializer):
    guest_email = serializers.EmailField(source="guest.email", read_only=True)

    class Meta:
        model = Review
        fields = ["id", "property", "guest", "guest_email", "rating", "comment", "created_at"]
        read_only_fields = ["guest", "created_at"]

    def validate(self, attrs):
        request = self.context["request"]
        prop = attrs["property"]
        today = timezone.now().date()
        has_completed_booking = Booking.objects.filter(
            property=prop,
            guest=request.user,
            status=Booking.Status.APPROVED,
            check_out__lte=today,
        ).exists()
        if not has_completed_booking and request.user.role != User.Role.ADMIN:
            raise serializers.ValidationError(
                "Отзыв бүткөн (аяктаган) бронированиеден кийин гана калтырылат."
            )
        return attrs


class PropertySerializer(serializers.ModelSerializer):
    owner_email = serializers.EmailField(source="owner.email", read_only=True)
    images = PropertyImageSerializer(many=True, read_only=True)
    amenities = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Amenity.objects.all(), required=False
    )
    avg_rating = serializers.FloatField(read_only=True)

    class Meta:
        model = Property
        fields = [
            "id",
            "owner",
            "owner_email",
            "title",
            "description",
            "price_per_night",
            "city",
            "address",
            "property_type",
            "rules",
            "max_guests",
            "bedrooms",
            "bathrooms",
            "amenities",
            "images",
            "avg_rating",
            "is_active",
            "is_approved",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["owner", "is_approved", "created_at", "updated_at"]


class BookingSerializer(serializers.ModelSerializer):
    guest_email = serializers.EmailField(source="guest.email", read_only=True)

    class Meta:
        model = Booking
        fields = [
            "id",
            "property",
            "guest",
            "guest_email",
            "check_in",
            "check_out",
            "status",
            "total_price",
            "created_at",
        ]
        read_only_fields = ["guest", "total_price", "created_at"]

    def validate(self, attrs):
        check_in = attrs.get("check_in", getattr(self.instance, "check_in", None))
        check_out = attrs.get("check_out", getattr(self.instance, "check_out", None))
        prop = attrs.get("property", getattr(self.instance, "property", None))

        if check_in and check_out and check_out <= check_in:
            raise serializers.ValidationError("check_out датасы check_in датасынан чоң болушу керек.")

        exclude_id = self.instance.pk if self.instance else None
        if prop and check_in and check_out and Booking.has_conflict(prop, check_in, check_out, exclude_id):
            raise serializers.ValidationError("Бул күндөргө башка тастыкталган бронь бар.")
        return attr