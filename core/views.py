from django.shortcuts import render

from destinations.models import Destination
from services.models import Service
from tours.models import TourPackage

from .models import FAQ, Testimonial


def home(request):
    featured_dest = Destination.objects.filter(is_active=True, is_featured=True)
    if not featured_dest:
        featured_dest = Destination.objects.filter(is_active=True)[:6]
    context = {
        "featured_destinations": featured_dest,
        "korea": Destination.objects.filter(slug="korea-selatan").first(),
        "featured_services": (
            Service.objects.filter(is_active=True)
            .select_related("category")[:6]
        ),
        "featured_tours": TourPackage.objects.filter(
            is_active=True, is_featured=True
        )[:3],
        "testimonials": Testimonial.objects.filter(is_active=True)[:6],
        "faqs": FAQ.objects.filter(is_active=True)[:8],
    }
    return render(request, "core/home.html", context)


def about(request):
    return render(request, "core/about.html")
