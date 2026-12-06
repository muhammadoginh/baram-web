from django.contrib import messages
from django.shortcuts import redirect, render

from destinations.models import Destination
from services.models import Service
from tours.models import TourPackage

from .forms import InquiryForm


def create(request):
    if request.method == "POST":
        form = InquiryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Terima kasih! Pesan Anda sudah masuk. Tim kami akan segera menghubungi.",
            )
            return redirect("inquiries:create")
    else:
        # Prefill dari query string, mis. /kontak/?type=tour&tour=<slug>
        initial = {}
        valid_types = {key for key, _ in InquiryForm.Meta.model.SERVICE_TYPE}
        stype = request.GET.get("type")
        if stype in valid_types:
            initial["service_type"] = stype

        if slug := request.GET.get("service"):
            if svc := Service.objects.filter(slug=slug).first():
                initial["service_type"] = "docs"
                initial["related_service"] = svc.pk
        if slug := request.GET.get("tour"):
            if tour := TourPackage.objects.filter(slug=slug).first():
                initial["service_type"] = "tour"
                initial["related_tour"] = tour.pk
        if slug := request.GET.get("destination"):
            if dest := Destination.objects.filter(slug=slug).first():
                initial["related_destination"] = dest.pk

        form = InquiryForm(initial=initial)

    return render(request, "inquiries/create.html", {"form": form})
