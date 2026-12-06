from django.core.exceptions import ValidationError
from django.db import models


class SiteSetting(models.Model):
    """Singleton: pengaturan kontak & brand yang dipakai di seluruh situs."""

    company_name = models.CharField("Nama brand", max_length=160, default="Baram")
    legal_name = models.CharField("Badan hukum", max_length=200, blank=True,
                                  default="CV Wisata Bahagia",
                                  help_text="Entitas legal, mis. 'CV Wisata Bahagia'")
    nib = models.CharField("NIB", max_length=40, blank=True,
                           help_text="Nomor Induk Berusaha (opsional, tampil di footer)")
    tagline = models.CharField(max_length=240, blank=True)
    whatsapp = models.CharField("Nomor WhatsApp", max_length=40, blank=True,
                                help_text="Format internasional tanpa +, mis. 62812xxxx")
    email = models.EmailField(blank=True, default="info@baram.co.id")
    phone = models.CharField(max_length=40, blank=True)
    address = models.TextField(blank=True)
    # Handle sosmed (tanpa @). IG & Threads pakai handle yang sama.
    ig_visa = models.CharField("IG/Threads Visa", max_length=60, blank=True,
                               help_text="tanpa @, mis. baram.visa")
    ig_tour = models.CharField("IG/Threads Tour", max_length=60, blank=True,
                               help_text="tanpa @, mis. baram.tour")
    facebook = models.URLField(blank=True)

    class Meta:
        verbose_name = "Pengaturan Situs"
        verbose_name_plural = "Pengaturan Situs"

    def __str__(self):
        return self.company_name

    @staticmethod
    def _clean_handle(h):
        return (h or "").lstrip("@").strip()

    @property
    def socials(self):
        """Daftar sosmed siap render: (label, instagram_url, threads_url, handle)."""
        out = []
        for label, handle in [("Visa & Dokumen", self.ig_visa), ("Tour & Travel", self.ig_tour)]:
            h = self._clean_handle(handle)
            if h:
                out.append({
                    "label": label,
                    "handle": h,
                    "instagram": f"https://instagram.com/{h}",
                    "threads": f"https://threads.net/@{h}",
                })
        return out

    def save(self, *args, **kwargs):
        self.pk = 1  # paksa singleton
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class Testimonial(models.Model):
    name = models.CharField(max_length=120)
    role = models.CharField(max_length=160, blank=True, help_text="mis. 'Klien Visa Schengen'")
    quote = models.TextField()
    rating = models.PositiveSmallIntegerField(default=5)
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("order", "-id")

    def __str__(self):
        return self.name

    def clean(self):
        if not 1 <= self.rating <= 5:
            raise ValidationError({"rating": "Rating harus 1–5."})


class FAQ(models.Model):
    CLUSTER = [("all", "Umum"), ("docs", "Dokumen & Visa"), ("tour", "Tour & Travel")]

    question = models.CharField(max_length=240)
    answer = models.TextField()
    cluster = models.CharField(max_length=10, choices=CLUSTER, default="all")
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ("order", "id")
        verbose_name = "FAQ"
        verbose_name_plural = "FAQ"

    def __str__(self):
        return self.question
