from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsGuest(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and getattr(request.user, "role", None) == "guest"
        )

    def has_object_permission(self, request, view, obj):
        guest = getattr(obj, "guest", None)
        return bool(guest == request.user)


class IsHost(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return bool(
            request.user
            and request.user.is_authenticated
            and getattr(request.user, "role", None) in ("host", "admin")
        )

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        owner = getattr(obj, "owner", None) or getattr(
            getattr(obj, "property", None), "owner", None
        )
        return bool(
            owner == request.user
            or getattr(request.user, "role", None) == "admin"
            or request.user.is_superuser
        )


class IsOwnerOrAdmin(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        if getattr(request.user, "role", None) == "admin" or request.user.is_superuser:
            return True
        owner = getattr(obj, "owner", None) or getattr(obj, "user", None)
        return owner == request.user


class IsBookingParticipantOrReviewAuthor(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        user = request.user
        if getattr(user, "role", None) == "admin" or user.is_superuser:
            return True
        if hasattr(obj, "guest") and hasattr(obj, "property"):
            return obj.guest == user or obj.property.owner == user
        if hasattr(obj, "guest"):
            return obj.guest == user
        return False