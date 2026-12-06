"""Isi data contoh biar situs nggak kosong pas preview. Idempotent."""
from django.core.management.base import BaseCommand

from core.models import FAQ, SiteSetting, Testimonial
from services.models import Service, ServiceCategory
from tours.models import TourPackage


class Command(BaseCommand):
    help = "Isi data contoh (demo) untuk preview."

    def handle(self, *args, **options):
        # Pengaturan situs
        site = SiteSetting.load()
        # Branding — selalu disetel biar konsisten.
        site.company_name = "Baram Tour"
        site.legal_name = "CV. WISATA BAHAGIA"
        site.tagline = "Your Journey, Our Priority"
        # Kontak — isi hanya jika masih kosong, supaya edit dari admin tidak tertimpa saat re-seed.
        contact_defaults = {
            "whatsapp": "6282319391190",
            "email": "info@baram.co.id",
            "phone": "+62 823-1939-1190",
            "address": "Bandung, Indonesia",
            "ig_visa": "baram.visa",
            "ig_tour": "baram.tour",
        }
        for field, value in contact_defaults.items():
            if not getattr(site, field, None):
                setattr(site, field, value)
        site.save()

        # Kategori + layanan (cluster docs)
        cats = {
            "terjemahan": ("Terjemahan", 1, [
                ("Terjemahan Tersumpah", "Terjemahan dokumen resmi oleh penerjemah tersumpah.",
                 150000, "2–3 hari kerja", "Dokumen asli / scan jelas\nBahasa tujuan"),
            ]),
            "apostille": ("Apostille", 2, [
                ("Apostille Kemenkumham", "Pengesahan dokumen untuk negara anggota Konvensi Apostille.",
                 350000, "3–5 hari kerja", "Dokumen asli\nFotokopi identitas"),
            ]),
            "legalisasi": ("Legalisasi", 3, [
                ("Legalisasi Kedutaan", "Legalisasi dokumen di kedutaan negara tujuan.",
                 500000, "5–10 hari kerja", "Dokumen yang sudah dilegalisir Kemenlu\nPaspor"),
                ("Legalisasi Kemenlu", "Legalisasi dokumen di Kementerian Luar Negeri.",
                 300000, "3–5 hari kerja", "Dokumen asli\nFotokopi identitas"),
            ]),
            "visa": ("Visa", 4, [
                ("Visa Schengen", "Pengurusan visa kunjungan ke negara-negara Schengen.",
                 1500000, "10–15 hari kerja", "Paspor min. 6 bulan\nFoto\nBukti keuangan\nItinerary"),
                ("Visa Jepang", "Pengurusan visa kunjungan ke Jepang.",
                 800000, "5–7 hari kerja", "Paspor\nFoto\nBukti keuangan"),
            ]),
        }
        for slug, (name, order, services) in cats.items():
            cat, _ = ServiceCategory.objects.get_or_create(
                slug=slug, defaults={"name": name, "cluster": "docs", "order": order}
            )
            for i, (sname, short, price, dur, req) in enumerate(services):
                Service.objects.get_or_create(
                    slug=f"{slug}-{i}",
                    defaults={
                        "category": cat, "name": sname, "short_desc": short,
                        "description": short + "\n\nProses cepat, transparan, dan dibantu sampai selesai.",
                        "price_from": price, "duration": dur, "requirements": req, "order": i,
                    },
                )

        # Tour custom arrangement — tema per musim (bukan paket harga tetap)
        tours = [
            ("Autumn di Korea", "Seoul – Nami – Petite France", "Musim Gugur (Okt–Nov)", "5–8 hari", None, True,
             "Nami Island\nGarden of Morning Calm\nSeoul city tour"),
            ("Autumn di Jepang", "Tokyo – Osaka – Kyoto", "Musim Gugur (Okt–Nov)", "6–10 hari", None, True,
             "Momiji (daun merah)\nGunung Fuji\nKuil Kyoto"),
            ("Eropa Musim Panas", "Prancis – Swiss – Italia", "Musim Panas (Jun–Agu)", "10–14 hari", None, False,
             "Menara Eiffel\nPegunungan Alpen\nVenesia & Roma"),
        ]
        for i, (title, dest, season, dur, price, feat, hl) in enumerate(tours):
            TourPackage.objects.get_or_create(
                slug=f"tour-{i}",
                defaults={
                    "title": title, "area": dest, "season": season,
                    "duration_hint": dur, "price_est": price, "is_featured": feat,
                    "highlights": hl,
                    "description": "Diatur custom sesuai tanggal, jumlah peserta, dan budget Anda.",
                    "includes": "Tiket pesawat\nHotel\nTransportasi\nItinerary disesuaikan",
                    "order": i,
                },
            )

        # Testimoni — HANYA isi dengan testimoni ASLI (dari admin). Jangan karang.
        testis = []
        for i, (name, role, quote, rating) in enumerate(testis):
            Testimonial.objects.get_or_create(
                name=name, defaults={"role": role, "quote": quote, "rating": rating, "order": i}
            )

        # FAQ
        faqs = [
            ("Berapa lama proses pengurusan visa?", "Tergantung negara tujuan, umumnya 5–15 hari kerja.", "docs"),
            ("Apakah bisa dibantu sampai selesai?", "Ya, kami dampingi dari persyaratan hingga dokumen jadi.", "all"),
            ("Apakah harga tour sudah termasuk tiket pesawat?", "Sebagian besar paket sudah termasuk tiket PP. Cek detail tiap paket.", "tour"),
        ]
        for i, (q, a, c) in enumerate(faqs):
            FAQ.objects.get_or_create(question=q, defaults={"answer": a, "cluster": c, "order": i})

        self.stdout.write(self.style.SUCCESS("Data contoh berhasil dibuat."))
