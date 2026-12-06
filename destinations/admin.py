from django.contrib import admin
from django.utils.html import format_html

from .models import Destination, VanArea, Vehicle, VisaOption, VisaType


class VisaOptionInline(admin.TabularInline):
    model = VisaOption
    extra = 0
    fields = ("entry_type", "process_type", "processing_time", "order",
              "is_active", "price", "dp", "supplier")
    # price/dp/supplier = INTERNAL. Tampil di admin saja, jangan bagikan ke klien.


class VehicleInline(admin.TabularInline):
    model = Vehicle
    extra = 0
    fields = ("name", "seats", "image", "description", "order", "is_active")


class VanAreaInline(admin.StackedInline):
    model = VanArea
    extra = 0
    fields = ("name", "name_local", "blurb", "service_hours", "routes",
              "order", "is_active")


@admin.register(Destination)
class DestinationAdmin(admin.ModelAdmin):
    list_display = ("thumb", "flag", "name", "region", "visa_count",
                    "tour_count", "order", "is_featured", "is_active")
    list_display_links = ("name",)
    list_editable = ("order", "is_featured", "is_active")
    list_filter = ("region", "is_featured", "is_active")
    search_fields = ("name", "tagline", "overview")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [VehicleInline, VanAreaInline]
    fieldsets = (
        (None, {"fields": ("name", "slug", "flag", "region", "order",
                           "is_featured", "is_active")}),
        ("Tampilan", {"fields": ("hero", "tagline", "best_time", "overview")}),
        ("Visa", {"fields": ("visa_intro",)}),
    )

    @admin.display(description="")
    def thumb(self, obj):
        if obj.hero:
            return format_html(
                '<img src="{}" style="height:36px;width:60px;border-radius:4px;'
                'object-fit:cover;">', obj.hero.url,
            )
        return format_html('<span style="font-size:22px">{}</span>',
                           obj.flag or "—")

    @admin.display(description="Visa")
    def visa_count(self, obj):
        return obj.visa_types.count()

    @admin.display(description="Tour")
    def tour_count(self, obj):
        return obj.tours.count()


@admin.register(VisaType)
class VisaTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "destination", "code", "option_count",
                    "order", "is_active")
    list_display_links = ("name",)
    list_editable = ("order", "is_active")
    list_filter = ("destination", "is_active")
    search_fields = ("name", "code", "destination__name")
    inlines = [VisaOptionInline]
    fieldsets = (
        (None, {"fields": ("destination", "name", "code", "order", "is_active")}),
        ("Info publik", {"fields": ("purposes", "validity", "stay",
                                    "requirements", "notes")}),
        ("Internal — JANGAN tampilkan ke klien", {
            "classes": ("collapse",),
            "fields": ("internal_notes",),
            "description": "Remarks mentah hasil import (bisa memuat harga). "
                           "Salin yang perlu ke field publik di atas.",
        }),
    )

    @admin.display(description="Opsi")
    def option_count(self, obj):
        return obj.options.count()
