from django.shortcuts import get_object_or_404, render

from .models import Destination


def index(request):
    """Grid semua destinasi aktif, dikelompokkan per region."""
    destinations = Destination.objects.filter(is_active=True)
    groups = {}
    for d in destinations:
        groups.setdefault(d.get_region_display(), []).append(d)
    regions = [{"name": name, "items": items} for name, items in groups.items()]
    return render(request, "destinations/index.html", {
        "destinations": destinations,
        "regions": regions,
    })


def detail(request, slug):
    destination = get_object_or_404(
        Destination.objects.prefetch_related(
            "visa_types__options", "tours", "vehicles", "van_areas",
        ),
        slug=slug, is_active=True,
    )
    related = (
        Destination.objects.filter(is_active=True)
        .exclude(pk=destination.pk)[:6]
    )
    return render(request, "destinations/detail.html", {
        "destination": destination,
        "related": related,
    })
