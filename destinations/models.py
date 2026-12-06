from django.db import models
from django.urls import reverse


def _lines(val):
    return [x.strip() for x in (val or "").splitlines() if x.strip()]


# Slug destinasi yang punya ikon bendera di static/img/flags/<slug>.svg
_FLAG_SLUGS = {
    "korea-selatan", "jepang", "china", "taiwan", "australia", "new-zealand",
    "dubai-uae", "schengen", "united-kingdom", "thailand", "india", "georgia",
}


class Destination(models.Model):
    """Satu negara/destinasi (mis. Korea Selatan). Tulang punggung situs —
    tiap destinasi punya paket Visa + Tour; sebagian punya add-on (sewa van)."""

    REGION = [
        ("asia_timur", "Asia Timur"),
        ("asia_tenggara", "Asia Tenggara"),
        ("asia_selatan", "Asia Selatan"),
        ("oseania", "Oseania"),
        ("timur_tengah", "Timur Tengah"),
        ("eropa", "Eropa"),
    ]

    name = models.CharField("Nama negara", max_length=120)
    slug = models.SlugField(unique=True)
    flag = models.CharField("Emoji bendera", max_length=8, blank=True,
                            help_text="mis. 🇰🇷")
    region = models.CharField(max_length=20, choices=REGION, default="asia_timur")
    hero = models.ImageField(upload_to="destinations/", blank=True)
    tagline = models.CharField(max_length=240, blank=True)
    overview = models.TextField(blank=True)
    best_time = models.CharField("Musim terbaik", max_length=160, blank=True)
    visa_intro = models.TextField("Intro visa", blank=True,
                                  help_text="opsional, tampil di atas daftar visa")
    is_featured = models.BooleanField("Tampil unggulan", default=False)
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("order", "name")
        verbose_name = "Destinasi"
        verbose_name_plural = "Destinasi"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("destinations:detail", args=[self.slug])

    @property
    def flag_img(self):
        """Path statis ikon bendera (SVG) — dipakai ganti emoji yang
        tidak ter-render di Windows. Kosong kalau belum ada filenya."""
        if self.slug in _FLAG_SLUGS:
            return f"img/flags/{self.slug}.svg"
        return ""

    # --- relasi aktif (dipakai template publik) ---
    @property
    def active_visa_types(self):
        return self.visa_types.filter(is_active=True)

    @property
    def active_tours(self):
        return self.tours.filter(is_active=True, kind="tour")

    @property
    def active_private_tours(self):
        return self.tours.filter(is_active=True, kind="private_tour")

    @property
    def active_guides(self):
        return self.tours.filter(is_active=True, kind="guide")

    @property
    def active_vehicles(self):
        return self.vehicles.filter(is_active=True)

    @property
    def active_van_areas(self):
        return self.van_areas.filter(is_active=True)

    @property
    def has_van(self):
        return self.active_van_areas.exists() or self.active_vehicles.exists()


class VisaType(models.Model):
    """Grup satu 'Tipe Visa' pada sebuah negara (mis. Tourism C-3-9)."""

    destination = models.ForeignKey(Destination, on_delete=models.CASCADE,
                                    related_name="visa_types")
    name = models.CharField("Tipe visa", max_length=200)
    code = models.CharField("Kode", max_length=60, blank=True)
    purposes = models.TextField("Tujuan kedatangan", blank=True,
                                help_text="satu per baris")
    validity = models.TextField("Masa berlaku", blank=True)
    stay = models.TextField("Izin tinggal", blank=True)
    requirements = models.TextField("Persyaratan", blank=True,
                                    help_text="satu per baris")
    notes = models.TextField("Catatan", blank=True)
    # INTERNAL — remarks mentah dari price list (bisa memuat harga). Admin-only,
    # JANGAN dirender publik. Admin menyalin manual ke field publik di atas.
    internal_notes = models.TextField("Remarks mentah (INTERNAL)", blank=True)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ("order", "id")
        verbose_name = "Jenis Visa"
        verbose_name_plural = "Jenis Visa"

    def __str__(self):
        return f"{self.destination.name} — {self.name}"

    @property
    def purpose_list(self):
        return _lines(self.purposes)

    @property
    def requirement_list(self):
        return _lines(self.requirements)

    @property
    def validity_list(self):
        return _lines(self.validity)

    @property
    def stay_list(self):
        return _lines(self.stay)

    @property
    def active_options(self):
        return self.options.filter(is_active=True)


class VisaOption(models.Model):
    """Satu baris pada tabel visa: kombinasi entry × proses.

    Harga/DP/supplier = INTERNAL (admin-only). JANGAN pernah dirender publik."""

    ENTRY = [
        ("single", "Single Entry"),
        ("double", "Double Entry"),
        ("multiple", "Multiple Entry"),
    ]

    visa_type = models.ForeignKey(VisaType, on_delete=models.CASCADE,
                                  related_name="options")
    entry_type = models.CharField("Jenis entry", max_length=12, choices=ENTRY,
                                  default="single")
    process_type = models.CharField("Jenis proses", max_length=60, blank=True,
                                    help_text="Reguler / Express / VIP + Express")
    processing_time = models.CharField("Estimasi proses", max_length=80, blank=True,
                                       help_text="mis. '10 - 13 hari'")
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    # ---- INTERNAL — admin-only, TIDAK ditampilkan ke publik ----
    price = models.DecimalField("Harga/pemohon (INTERNAL)", max_digits=12,
                                decimal_places=0, null=True, blank=True)
    dp = models.CharField("DP (INTERNAL)", max_length=40, blank=True)
    supplier = models.CharField("Supplier (INTERNAL)", max_length=60, blank=True,
                                help_text="mis. PT GEH / PT KVAC")

    class Meta:
        ordering = ("order", "id")
        verbose_name = "Opsi Visa"
        verbose_name_plural = "Opsi Visa"

    def __str__(self):
        label = self.get_entry_type_display()
        return f"{label} · {self.process_type}" if self.process_type else label


class Vehicle(models.Model):
    """Armada van (mis. Staria, Solati) — dipakai untuk add-on sewa van."""

    destination = models.ForeignKey(Destination, on_delete=models.CASCADE,
                                    related_name="vehicles")
    name = models.CharField("Nama armada", max_length=80)
    seats = models.CharField("Kapasitas", max_length=40, blank=True,
                             help_text="mis. '7–11 kursi'")
    image = models.ImageField(upload_to="destinations/vehicles/", blank=True)
    description = models.CharField(max_length=240, blank=True)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ("order", "name")
        verbose_name = "Armada (Van)"
        verbose_name_plural = "Armada (Van)"

    def __str__(self):
        return self.name


class VanArea(models.Model):
    """Area layanan van (mis. Seoul/Busan/Jeju) + daftar rute."""

    destination = models.ForeignKey(Destination, on_delete=models.CASCADE,
                                    related_name="van_areas")
    name = models.CharField("Area", max_length=80)
    name_local = models.CharField("Nama lokal", max_length=40, blank=True,
                                  help_text="mis. 서울")
    blurb = models.CharField("Tagline area", max_length=160, blank=True)
    service_hours = models.CharField("Jam layanan", max_length=40, blank=True,
                                     help_text="mis. '10 Jam'")
    routes = models.TextField("Daftar rute", blank=True, help_text="satu per baris")
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ("order", "name")
        verbose_name = "Area Van"
        verbose_name_plural = "Area Van"

    def __str__(self):
        return self.name

    @property
    def route_list(self):
        return _lines(self.routes)
