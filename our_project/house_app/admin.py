from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from modeltranslation.admin import TranslationAdmin

from .models import Amenity, Booking, Image, Property, Review

User = get_user_model()

try:
    admin.site.unregister(User)
except admin.sites.NotRegistered:
    pass


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("id", "email", "username", "is_staff", "is_active")
    list_filter = ("is_staff", "is_active")
    search_fields = ("email", "username")
    ordering = ("-id",)


class ImageInline(admin.TabularInline):
    model = Image
    extra = 1


@admin.register(Amenity)
class AmenityAdmin(TranslationAdmin):
    list_display = ("id", "name", "icon")
    search_fields = ("name",)


@admin.register(Property)
class PropertyAdmin(TranslationAdmin):
    list_display = (
        "id",
        "title",
        "city",
        "property_type",
        "price_per_night",
        "owner",
        "is_active",
        "is_approved",
        "created_at",
    )
    list_filter = ("city", "property_type", "is_active", "is_approved", "amenities")
    search_fields = ("title", "description", "city", "address", "owner__email")
    list_editable = ("is_active", "is_approved")
    filter_horizontal = ("amenities",)
    inlines = [ImageInline]


@admin.register(Image)
class ImageAdmin(admin.ModelAdmin):
    list_display = ("id", "property", "is_main", "created_at")
    list_filter = ("is_main",)


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("id", "property", "guest", "check_in", "check_out", "status", "total_price", "created_at")
    list_filter = ("status", "check_in", "check_out")
    search_fields = ("property__title", "guest__email")
    list_editable = ("status",)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("id", "property", "guest", "rating", "created_at")
    list_filter = ("rating", "created_at")
    search_fields = ("property__title", "guest__email", "comment")