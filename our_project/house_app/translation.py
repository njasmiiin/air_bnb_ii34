from modeltranslation.translator import TranslationOptions, register

from .models import Amenity, Property


@register(Amenity)
class AmenityTranslationOptions(TranslationOptions):
    fields = ("name",)


@register(Property)
class PropertyTranslationOptions(TranslationOptions):
    fields = ("title", "description")