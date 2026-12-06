from django.shortcuts import get_object_or_404, render

from .models import Service, ServiceCategory


def index(request):
    categories = (
        ServiceCategory.objects.filter(cluster="docs")
        .prefetch_related("services")
    )
    return render(request, "services/index.html", {"categories": categories})


def detail(request, slug):
    service = get_object_or_404(
        Service.objects.select_related("category"), slug=slug, is_active=True
    )
    related = (
        Service.objects.filter(category=service.category, is_active=True)
        .exclude(pk=service.pk)[:4]
    )
    return render(request, "services/detail.html", {"service": service, "related": related})
