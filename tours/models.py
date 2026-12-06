from django.db import models
from django.urls import reverse


class TourPackage(models.Model):
    """Tour = custom arrangement. Bukan paket harga tetap — ini destinasi/tema
    per musim sebagai inspirasi; harga diatur sesuai kebutuhan klien."""

    KIND = [
        ("tour", "Tour"),
        ("private_tour", "Private Tour"),
        ("guide", "Tour Guide Harian"),
    ]

    title = models.CharField("Judul / Tema", max_length=200,
                             help_text="mis. 'Autumn di Korea', 'Tour Jepang'")
    slug = models.SlugField(unique=True)
    destination = models.ForeignKey(
        "destinations.Destination", on_delete=models.SET_NULL,
        null=True, blank=True, related_name="tours",
        verbose_name="Destinasi (negara)",
    )
    kind = models.CharField("Jenis", max_length=20, choices=KIND, default="tour")
    area = models.CharField("Kota / area", max_length=160, blank=True, default="",
                            help_text="mis. Seoul (opsional)")
    season = models.CharField("Musim / Periode", max_length=120, blank=True,
                              help_text="mis. 'Ramadhan (Mar–Apr)', 'Musim Gugur (Okt–Nov)', 'Sepanjang tahun'")
    duration_hint = models.CharField("Estimasi durasi", max_length=100, blank=True,
                                     help_text="mis. '9–12 hari' (opsional)")
    price_est = models.DecimalField("Estimasi mulai (opsional)", max_digits=12,
                                    decimal_places=0, null=True, blank=True,
                                    help_text="Kosongkan kalau mau 'harga sesuai kebutuhan'")
    cover = models.ImageField(upload_to="tours/", blank=True)
    highlights = models.TextField(blank=True, help_text="satu poin per baris")
    description = models.TextField(blank=True)
    includes = models.TextField("Bisa diatur", blank=True, help_text="satu poin per baris")
    is_featured = models.BooleanField("Tampil unggulan", default=False)
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("order", "-id")
        verbose_name = "Tour (Custom)"
        verbose_name_plural = "Tour (Custom)"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("tours:detail", args=[self.slug])

    @property
    def highlight_list(self):
        return [h.strip() for h in self.highlights.splitlines() if h.strip()]

    @property
    def include_list(self):
        return [i.strip() for i in self.includes.splitlines() if i.strip()]

    @property
    def place(self):
        """Nama tempat untuk ditampilkan: negara (FK) atau fallback area."""
        if self.destination_id:
            name = self.destination.name
            return f"{self.area} · {name}" if self.area else name
        return self.area
