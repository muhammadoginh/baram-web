from django.contrib import admin
from django.utils.html import format_html

from .models import TourPackage


@admin.register(TourPackage)
class TourPackageAdmin(admin.ModelAdmin):
    list_display = ("thumb", "title", "destination", "kind", "area", "season",
                    "order", "is_featured", "is_active")
    list_display_links = ("title",)
    list_editable = ("order", "is_featured", "is_active")
    list_filter = ("kind", "is_featured", "is_active", "destination", "season")
    search_fields = ("title", "destination__name", "area", "season", "highlights")
    list_select_related = ("destination",)
    autocomplete_fields = ("destination",)
    prepopulated_fields = {"slug": ("title",)}
    fieldsets = (
        (None, {"fields": ("title", "slug", "destination", "kind", "area",
                           "cover", "order", "is_featured", "is_active")}),
        ("Musim & Estimasi", {"fields": ("season", "duration_hint", "price_est")}),
        ("Konten", {"fields": ("highlights", "description", "includes")}),
    )

    @admin.display(description="")
    def thumb(self, obj):
        if obj.cover:
            return format_html(
                '<img src="{}" style="height:40px;border-radius:4px;object-fit:cover;">',
                obj.cover.url,
            )
        return "—"
