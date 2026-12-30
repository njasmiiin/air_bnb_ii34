import django_filters

from .models import Property


class PropertyFilter(django_filters.FilterSet):
    min_price = django_filters.NumberFilter(
        field_name="price_per_night", lookup_expr="gte"
    )
    max_price = django_filters.NumberFilter(
        field_name="price_per_night", lookup_expr="lte"
    )
    min_guests = django_filters.NumberFilter(
        field_name="max_guests", lookup_expr="gte"
    )
    city = django_filters.CharFilter(field_name="city", lookup_expr="iexact")

    class Meta:
        model = Property
        fields = [
            "city",
            "property_type",
            "amenities",
            "is_active",
            "is_approved",
        ]