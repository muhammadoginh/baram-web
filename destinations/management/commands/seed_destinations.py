"""Isi konten tampilan destinasi (tagline, unggulan) + data Sewa Van Korea.

Idempotent & non-destruktif: hanya mengisi field tampilan yang masih kosong
(tidak menimpa editan admin), dan get_or_create untuk armada/area van.
Data visa diimport terpisah via `import_visa`.
"""
from django.core.management.base import BaseCommand

from destinations.models import Destination, VanArea, Vehicle

# tagline netral (editable di admin) — TANPA harga
TAGLINES = {
    "korea-selatan": "K-culture, musim gugur & tour kota",
    "jepang": "Sakura, momiji & kota modern",
    "china": "Sejarah, metropolitan & alam",
    "taiwan": "Kota, kuliner & alam jadi satu",
    "australia": "Kota pantai, satwa & alam luas",
    "new-zealand": "Alam dramatis & petualangan",
    "dubai-uae": "Kemewahan kota gurun & belanja",
    "schengen": "Jelajah lintas negara Eropa",
    "united-kingdom": "Kota klasik Inggris Raya",
    "thailand": "Pantai, kuil & kuliner Asia Tenggara",
    "india": "Warisan budaya & warna India",
    "georgia": "Permata Kaukasus, alam & kota tua",
}
FEATURED = {"korea-selatan", "jepang", "china", "taiwan", "thailand", "schengen"}

# 12 destinasi dasar (nama/bendera/region) — dibuat tanpa Excel.
# Harga/visa tetap internal dan diimport terpisah via `import_visa` (lokal).
DESTINATIONS = [
    ("korea-selatan", "Korea Selatan", "🇰🇷", "asia_timur"),
    ("jepang", "Jepang", "🇯🇵", "asia_timur"),
    ("china", "China", "🇨🇳", "asia_timur"),
    ("taiwan", "Taiwan", "🇹🇼", "asia_timur"),
    ("thailand", "Thailand", "🇹🇭", "asia_tenggara"),
    ("india", "India", "🇮🇳", "asia_selatan"),
    ("australia", "Australia", "🇦🇺", "oseania"),
    ("new-zealand", "New Zealand", "🇳🇿", "oseania"),
    ("dubai-uae", "Dubai (UAE)", "🇦🇪", "timur_tengah"),
    ("schengen", "Schengen (Eropa)", "🇪🇺", "eropa"),
    ("united-kingdom", "United Kingdom", "🇬🇧", "eropa"),
    ("georgia", "Georgia", "🇬🇪", "eropa"),
]

VEHICLES = [
    ("Hyundai Staria", "", "Van premium, nyaman untuk rombongan kecil–menengah."),
    ("Hyundai Solati", "", "Minibus lapang untuk rombongan besar."),
]

VAN_AREAS = [
    ("Seoul", "서울", "City tour, cultural & nature trip", "10 Jam",
     ["Airport Meeting / Sending", "Seoul Tour", "Airport Pick Up + Seoul Tour",
      "Seoul Tour + Airport Sending", "Suwon Tour", "DMZ Tour", "Nami Island Tour",
      "Garden of Morning Calm Tour", "Petite France Tour",
      "Alpaca World & Vivaldi Park"]),
    ("Busan", "부산", "Sea, beach & city vibes", "9 Jam",
     ["Busan Tour", "PUS Airport Meeting / Sending", "Busan Station Meeting / Sending"]),
    ("Jeju", "제주", "Nature, island & fresh air", "9 Jam",
     ["Airport From Jeju", "Airport From Seogwipo", "Jeju Tour"]),
]


class Command(BaseCommand):
    help = "Isi tagline/unggulan destinasi + data Sewa Van Korea (idempotent)."

    def handle(self, *args, **opts):
        # Buat 12 destinasi dasar bila belum ada (tanpa Excel).
        created = 0
        for i, (slug, name, flag, region) in enumerate(DESTINATIONS):
            _, was_created = Destination.objects.get_or_create(
                slug=slug,
                defaults=dict(name=name, flag=flag, region=region,
                              order=i, is_active=True),
            )
            if was_created:
                created += 1
        self.stdout.write(f"Destinasi dibuat: {created} (total 12).")

        # Tagline + unggulan (isi hanya bila kosong)
        for slug, tagline in TAGLINES.items():
            d = Destination.objects.filter(slug=slug).first()
            if not d:
                continue
            changed = []
            if not d.tagline:
                d.tagline = tagline
                changed.append("tagline")
            if slug in FEATURED and not d.is_featured:
                d.is_featured = True
                changed.append("is_featured")
            if changed:
                d.save(update_fields=changed)

        # Sewa Van Korea
        korea = Destination.objects.filter(slug="korea-selatan").first()
        if korea:
            if not korea.overview:
                korea.overview = (
                    "Private tour, tour guide harian, dan sewa van (Staria/Solati) "
                    "untuk perjalanan fleksibel di Korea — Seoul, Busan, hingga Jeju."
                )
                korea.save(update_fields=["overview"])
            for i, (name, seats, desc) in enumerate(VEHICLES):
                Vehicle.objects.get_or_create(
                    destination=korea, name=name,
                    defaults=dict(seats=seats, description=desc, order=i),
                )
            for i, (name, local, blurb, hours, routes) in enumerate(VAN_AREAS):
                VanArea.objects.get_or_create(
                    destination=korea, name=name,
                    defaults=dict(name_local=local, blurb=blurb,
                                  service_hours=hours, routes="\n".join(routes),
                                  order=i),
                )

        self.stdout.write(self.style.SUCCESS(
            "Selesai: tagline/unggulan destinasi + Sewa Van Korea."))
