from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from destinations.models import Destination
from services.models import Service
from tours.models import TourPackage


class StaticSitemap(Sitemap):
    priority = 0.8
    changefreq = "weekly"

    def items(self):
        return ["core:home", "core:about", "destinations:index",
                "services:index", "tours:index", "inquiries:create"]

    def location(self, item):
        return reverse(item)


class DestinationSitemap(Sitemap):
    priority = 0.9
    changefreq = "weekly"

    def items(self):
        return Destination.objects.filter(is_active=True)
    # pakai Destination.get_absolute_url()


class ServiceSitemap(Sitemap):
    priority = 0.7
    changefreq = "weekly"

    def items(self):
        return Service.objects.filter(is_active=True)
    # pakai Service.get_absolute_url()


class TourSitemap(Sitemap):
    priority = 0.7
    changefreq = "weekly"

    def items(self):
        return TourPackage.objects.filter(is_active=True)
    # pakai TourPackage.get_absolute_url()
