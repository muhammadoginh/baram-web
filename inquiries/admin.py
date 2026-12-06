from django.contrib import admin
from django.utils.html import format_html

from .models import Inquiry


@admin.register(Inquiry)
class InquiryAdmin(admin.ModelAdmin):
    list_display = ("name", "wa_link", "service_type", "related",
                    "status_badge", "created_at")
    list_filter = ("status", "service_type", "created_at")
    search_fields = ("name", "phone", "email", "message")
    date_hierarchy = "created_at"
    list_select_related = ("related_service", "related_tour", "related_destination")
    readonly_fields = ("created_at",)
    list_per_page = 50
    actions = ["mark_contacted", "mark_done"]

    @admin.display(description="WhatsApp")
    def wa_link(self, obj):
        num = obj.phone.lstrip("+").replace(" ", "").replace("-", "")
        return format_html(
            '<a href="https://wa.me/{}" target="_blank">{}</a>', num, obj.phone
        )

    @admin.display(description="Terkait")
    def related(self, obj):
        return (obj.related_service or obj.related_tour
                or obj.related_destination or "—")

    @admin.display(description="Status")
    def status_badge(self, obj):
        colors = {
            "new": "#2563eb", "contacted": "#d97706", "process": "#7c3aed",
            "done": "#16a34a", "lost": "#6b7280",
        }
        return format_html(
            '<span style="background:{};color:#fff;padding:2px 8px;'
            'border-radius:999px;font-size:11px;">{}</span>',
            colors.get(obj.status, "#6b7280"), obj.get_status_display(),
        )

    @admin.action(description="Tandai: Dihubungi")
    def mark_contacted(self, request, queryset):
        queryset.update(status="contacted")

    @admin.action(description="Tandai: Selesai")
    def mark_done(self, request, queryset):
        queryset.update(status="done")
