from django.contrib import admin

from .models import Card, Category, District, Region


@admin.register(Region)
class RegionAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(District)
class DistrictAdmin(admin.ModelAdmin):
    list_display = ("name", "region", "slug")
    list_filter = ("region",)
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}

@admin.register(Card)
class CardAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "owner",
        "card_type",
        "status",
        "region",
        "is_featured",
        "views_count",
        "created_at",
    )
    list_filter = ("status", "card_type", "region", "category", "is_featured")
    search_fields = ("name", "slug", "owner__email")
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ("views_count", "created_at", "updated_at")