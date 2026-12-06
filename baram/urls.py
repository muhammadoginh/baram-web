from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path
from django.views.generic import TemplateView

from core.sitemaps import (
    DestinationSitemap,
    ServiceSitemap,
    StaticSitemap,
    TourSitemap,
)

admin.site.site_header = "Baram Tour Admin"
admin.site.site_title = "Baram Tour"
admin.site.index_title = "Kelola Destinasi, Visa, Tour & Inquiry"

sitemaps = {
    "static": StaticSitemap,
    "destinations": DestinationSitemap,
    "services": ServiceSitemap,
    "tours": TourSitemap,
}

urlpatterns = [
    path("admin/", admin.site.urls),
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="sitemap"),
    path("robots.txt", TemplateView.as_view(
        template_name="robots.txt", content_type="text/plain")),
    path("", include("core.urls")),
    path("destinasi/", include("destinations.urls")),
    path("layanan/", include("services.urls")),
    path("tour/", include("tours.urls")),
    path("kontak/", include("inquiries.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
