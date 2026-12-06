"""Tempelkan foto dari `seed_assets/` ke Destination.hero & Vehicle.image.

Sumber foto di-commit di `seed_assets/` (kecil & teroptimasi); file media aktual
disalin ke MEDIA_ROOT saat command ini dijalankan (media/ di-gitignore).

Idempotent: kalau objek sudah punya foto, dilewati — kecuali pakai --force.

    python manage.py attach_photos            # isi yang masih kosong
    python manage.py attach_photos --force     # timpa semua
"""
from pathlib import Path

from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand

from destinations.models import Destination, Vehicle
from tours.models import TourPackage

ASSETS = Path(settings.BASE_DIR) / "seed_assets"

# Cover tour ber-logo: cocokkan kata kunci pada judul -> nama file di seed_assets/tours/
TOUR_KEYS = (
    ("korea", "autumn-korea"),
    ("jepang", "autumn-jepang"),
    ("eropa", "eropa"),
)


class Command(BaseCommand):
    help = "Tempelkan foto seed_assets/ ke hero destinasi & foto armada."

    def add_arguments(self, parser):
        parser.add_argument(
            "--force", action="store_true",
            help="Timpa foto yang sudah ada.",
        )

    def handle(self, *args, **options):
        force = options["force"]
        n_dest = n_veh = 0

        # --- Hero destinasi: seed_assets/destinations/<slug>.jpg ---
        dest_dir = ASSETS / "destinations"
        for dest in Destination.objects.all():
            path = dest_dir / f"{dest.slug}.jpg"
            if not path.exists():
                continue
            if dest.hero and not force:
                continue
            with path.open("rb") as fh:
                dest.hero.save(f"{dest.slug}.jpg", File(fh), save=True)
            n_dest += 1
            self.stdout.write(f"  hero  {dest.slug}")

        # --- Foto armada: cocokkan nama (solati/staria) ---
        veh_dir = ASSETS / "vehicles"
        for veh in Vehicle.objects.all():
            key = None
            name = (veh.name or "").lower()
            for k in ("solati", "staria"):
                if k in name:
                    key = k
                    break
            if not key:
                continue
            path = veh_dir / f"{key}.jpg"
            if not path.exists():
                continue
            if veh.image and not force:
                continue
            with path.open("rb") as fh:
                veh.image.save(f"{key}.jpg", File(fh), save=True)
            n_veh += 1
            self.stdout.write(f"  armada {veh.name} -> {key}")

        # --- Cover tour (foto ber-logo) ---
        n_tour = 0
        tour_dir = ASSETS / "tours"
        for tour in TourPackage.objects.all():
            title = (tour.title or "").lower()
            key = next((fname for kw, fname in TOUR_KEYS if kw in title), None)
            if not key:
                continue
            path = tour_dir / f"{key}.jpg"
            if not path.exists():
                continue
            if tour.cover and not force:
                continue
            with path.open("rb") as fh:
                tour.cover.save(f"{key}.jpg", File(fh), save=True)
            n_tour += 1
            self.stdout.write(f"  tour   {tour.title} -> {key}")

        self.stdout.write(self.style.SUCCESS(
            f"Selesai. Hero destinasi: {n_dest}, foto armada: {n_veh}, cover tour: {n_tour}."
        ))
