from django.contrib import admin

from .models import Service, ServiceCategory


class ServiceInline(admin.TabularInline):
    model = Service
    extra = 1
    fields = ("name", "slug", "price_from", "duration", "order", "is_active")
    prepopulated_fields = {"slug": ("name",)}
    show_change_link = True


@admin.register(ServiceCategory)
class ServiceCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "cluster", "order", "service_count")
    list_editable = ("order",)
    list_filter = ("cluster",)
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}
    inlines = [ServiceInline]

    @admin.display(description="Jumlah layanan")
    def service_count(self, obj):
        return obj.services.count()


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price_from", "duration", "order", "is_active")
    list_editable = ("order", "is_active")
    list_filter = ("category__cluster", "category", "is_active")
    search_fields = ("name", "short_desc", "description")
    prepopulated_fields = {"slug": ("name",)}
    list_select_related = ("category",)
    fieldsets = (
        (None, {"fields": ("category", "name", "slug", "order", "is_active")}),
        ("Konten", {"fields": ("short_desc", "description", "requirements")}),
        ("Harga & Estimasi", {"fields": ("price_from", "duration")}),
    )
