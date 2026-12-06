from django.db import models
from django.urls import reverse


class ServiceCategory(models.Model):
    CLUSTER = [("docs", "Dokumen & Visa")]

    name = models.CharField(max_length=120)  # "Terjemahan", "Apostille", "Legalisasi", "Visa"
    slug = models.SlugField(unique=True)
    cluster = models.CharField(max_length=20, choices=CLUSTER, default="docs")
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=60, blank=True, help_text="nama ikon / emoji opsional")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("order", "name")
        verbose_name = "Kategori Layanan"
        verbose_name_plural = "Kategori Layanan"

    def __str__(self):
        return self.name


class Service(models.Model):
    category = models.ForeignKey(
        ServiceCategory, on_delete=models.CASCADE, related_name="services"
    )
    name = models.CharField(max_length=200)  # "Legalisasi Kemenkumham", "Visa Schengen"
    slug = models.SlugField(unique=True)
    short_desc = models.CharField(max_length=300)
    description = models.TextField()
    price_from = models.DecimalField(
        "Harga mulai", max_digits=12, decimal_places=0, null=True, blank=True
    )
    duration = models.CharField(
        "Estimasi waktu", max_length=100, blank=True, help_text="mis. '3–5 hari kerja'"
    )
    requirements = models.TextField("Persyaratan", blank=True,
                                    help_text="satu syarat per baris")
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("order", "name")
        verbose_name = "Layanan"
        verbose_name_plural = "Layanan"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("services:detail", args=[self.slug])

    @property
    def requirement_list(self):
        return [r.strip() for r in self.requirements.splitlines() if r.strip()]
