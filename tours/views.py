from django.shortcuts import get_object_or_404, render

from .models import TourPackage


def index(request):
    tours = TourPackage.objects.filter(is_active=True)
    return render(request, "tours/index.html", {"tours": tours})


def detail(request, slug):
    tour = get_object_or_404(TourPackage, slug=slug, is_active=True)
    related = (
        TourPackage.objects.filter(is_active=True)
        .exclude(pk=tour.pk)[:3]
    )
    return render(request, "tours/detail.html", {"tour": tour, "related": related})
