from django.db import models


class Inquiry(models.Model):
    SERVICE_TYPE = [
        ("docs", "Dokumen/Visa"),
        ("tour", "Tour"),
        ("other", "Lainnya"),
    ]
    STATUS = [
        ("new", "Baru"),
        ("contacted", "Dihubungi"),
        ("process", "Proses"),
        ("done", "Selesai"),
        ("lost", "Batal"),
    ]

    name = models.CharField("Nama", max_length=160)
    phone = models.CharField("No. WhatsApp", max_length=40)
    email = models.EmailField(blank=True)
    service_type = models.CharField("Jenis layanan", max_length=10, choices=SERVICE_TYPE)
    related_service = models.ForeignKey(
        "services.Service", null=True, blank=True, on_delete=models.SET_NULL
    )
    related_tour = models.ForeignKey(
        "tours.TourPackage", null=True, blank=True, on_delete=models.SET_NULL
    )
    related_destination = models.ForeignKey(
        "destinations.Destination", null=True, blank=True, on_delete=models.SET_NULL,
        verbose_name="Destinasi terkait",
    )
    message = models.TextField("Pesan", blank=True)
    status = models.CharField(max_length=12, choices=STATUS, default="new")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)
        verbose_name = "Inquiry"
        verbose_name_plural = "Inquiry"

    def __str__(self):
        return f"{self.name} — {self.get_service_type_display()}"
