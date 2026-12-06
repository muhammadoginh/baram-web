"""Import data visa dari price list Excel B2B ke model Destination/VisaType/VisaOption.

Harga/DP/supplier disimpan sebagai field INTERNAL (admin-only) — JANGAN tampil publik.
Remarks mentah (bisa memuat harga) masuk ke VisaType.internal_notes, bukan field publik.

Pakai:
    python manage.py import_visa "/path/UPDATED_HARGA VISA ....xlsx"
    python manage.py import_visa "<path>" --reset     # bangun ulang bersih
"""
import re

from django.core.management.base import BaseCommand, CommandError
from django.utils.text import slugify

from destinations.models import Destination, VisaOption, VisaType

# Metadata 12 destinasi (branding dikontrol di sini, bukan dari nama sheet)
DEST_META = {
    "KOREA SELATAN": dict(name="Korea Selatan", slug="korea-selatan", flag="🇰🇷", region="asia_timur"),
    "JEPANG": dict(name="Jepang", slug="jepang", flag="🇯🇵", region="asia_timur"),
    "CHINA": dict(name="China", slug="china", flag="🇨🇳", region="asia_timur"),
    "TAIWAN": dict(name="Taiwan", slug="taiwan", flag="🇹🇼", region="asia_timur"),
    "AUSTRALIA": dict(name="Australia", slug="australia", flag="🇦🇺", region="oseania"),
    "NEW ZEALAND": dict(name="New Zealand", slug="new-zealand", flag="🇳🇿", region="oseania"),
    "DUBAI UAE": dict(name="Dubai (UAE)", slug="dubai-uae", flag="🇦🇪", region="timur_tengah"),
    "SCHENGEN": dict(name="Schengen (Eropa)", slug="schengen", flag="🇪🇺", region="eropa"),
    "UNITED KINGDOM": dict(name="United Kingdom", slug="united-kingdom", flag="🇬🇧", region="eropa"),
    "THAILAND": dict(name="Thailand", slug="thailand", flag="🇹🇭", region="asia_tenggara"),
    "INDIA": dict(name="India", slug="india", flag="🇮🇳", region="asia_selatan"),
    "GEORGIA": dict(name="Georgia", slug="georgia", flag="🇬🇪", region="eropa"),
}

NUM_RE = re.compile(r"^\d+(?:[.,]\d+)?$")


def _s(v):
    return "" if v is None else str(v).strip()


def is_num(s):
    return bool(NUM_RE.match(s.replace(" ", "")))


def parse_price(v):
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return int(round(v))
    s = str(v).strip().replace(".", "").replace(",", "").replace("Rp", "").strip()
    return int(s) if s.isdigit() else None


def map_entry(text):
    t = text.lower()
    if "multiple" in t:
        return "multiple"
    if "double" in t:
        return "double"
    return "single"


def clean_sheet_key(title):
    # "1. KOREA SELATAN" -> "KOREA SELATAN"
    return re.sub(r"^\s*\d+\.\s*", "", title).strip().upper()


class Command(BaseCommand):
    help = "Import visa dari Excel B2B ke Destination/VisaType/VisaOption (harga internal)."

    def add_arguments(self, parser):
        parser.add_argument("path", help="path file .xlsx")
        parser.add_argument("--reset", action="store_true",
                            help="hapus VisaType destinasi terkait lalu import ulang bersih")
        parser.add_argument("--supplier", default="PT GEH",
                            help="label supplier untuk harga (internal)")

    def handle(self, *args, **opts):
        try:
            import openpyxl
        except ImportError:
            raise CommandError("openpyxl belum terpasang. pip install openpyxl")

        path = opts["path"]
        supplier = opts["supplier"]
        try:
            wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
        except FileNotFoundError:
            raise CommandError(f"File tidak ditemukan: {path}")

        total_types = total_opts = 0

        for order, ws in enumerate(wb.worksheets):
            key = clean_sheet_key(ws.title)
            meta = DEST_META.get(key)
            if not meta:
                self.stdout.write(self.style.WARNING(
                    f"  (lewati sheet tak dikenal: {ws.title})"))
                continue

            dest, _ = Destination.objects.get_or_create(
                slug=meta["slug"],
                defaults=dict(name=meta["name"], flag=meta["flag"],
                              region=meta["region"], order=order),
            )
            if opts["reset"]:
                dest.visa_types.all().delete()

            n_types, n_opts = self._import_sheet(ws, dest, supplier, opts["reset"])
            total_types += n_types
            total_opts += n_opts
            self.stdout.write(f"  {meta['flag']} {meta['name']}: "
                              f"{n_types} jenis visa, {n_opts} opsi")

        self.stdout.write(self.style.SUCCESS(
            f"Selesai. {total_types} jenis visa, {total_opts} opsi. "
            f"Harga tersimpan INTERNAL (admin-only)."))

    def _import_sheet(self, ws, dest, supplier, reset):
        current = None          # VisaType aktif
        entry_ff = "single"     # forward-fill entry
        in_remarks = False
        notes = {}              # VisaType -> list[str]
        type_order = 0
        opt_i = 0               # urutan opsi dalam satu VisaType (jadi natural key)
        n_types = n_opts = 0
        blanks = 0

        def add_note(t, line):
            if t is not None and line:
                notes.setdefault(t.pk, []).append(line)

        for row in ws.iter_rows(values_only=True):
            cells = [_s(c) for c in (row or [])]
            cells += [""] * (7 - len(cells))
            c0, c1, c2, c3, c4, c5, c6 = cells[:7]
            joined = " ".join(x for x in cells if x).strip()
            if not joined:
                # Sheet sumber punya blok sisa copy-paste jauh di bawah,
                # dipisah gap kosong besar. Stop di gap besar → buang junk.
                blanks += 1
                if blanks >= 20:
                    break
                continue
            blanks = 0

            # Header tabel -> mulai blok baru
            if c0.lower() == "no" and c1.lower().startswith("tipe visa"):
                in_remarks = False
                entry_ff = "single"
                continue

            # Baris bernomor = Jenis Visa baru (mis. 1.0, 2.0)
            if is_num(c0):
                in_remarks = False
                type_order += 1
                name = c1 or f"Visa {c0}"
                current, _created = VisaType.objects.get_or_create(
                    destination=dest, name=name,
                    defaults=dict(order=type_order),
                )
                current.order = type_order
                n_types += 1
                entry_ff = map_entry(c2) if c2 else "single"
                opt_i = 0
                if self._make_option(current, opt_i, c2 or entry_ff, c3, c4, c5, c6, supplier) is not None:
                    opt_i += 1
                    n_opts += 1
                continue

            # Mulai remarks
            if joined.upper().startswith("REMARKS") or c0.upper().startswith("REMARKS"):
                in_remarks = True
                continue

            if in_remarks:
                add_note(current, joined)
                continue

            # Baris lanjutan dalam tabel
            if current is None:
                continue

            # Baris opsi (punya proses/estimasi/harga) vs teks nyasar
            if c2 or c3 or c4 or c5:
                if c2:
                    entry_ff = map_entry(c2)
                created = self._make_option(current, opt_i, c2 or entry_ff,
                                            c3, c4, c5, c6, supplier)
                if created is not None:
                    opt_i += 1
                    n_opts += 1
            else:
                add_note(current, joined)

        # Tulis internal_notes sekali (idempotent)
        for t in VisaType.objects.filter(destination=dest):
            lines = notes.get(t.pk)
            if lines:
                t.internal_notes = "\n".join(lines)
                t.save(update_fields=["internal_notes", "order"])
            else:
                t.save(update_fields=["order"])

        return n_types, n_opts

    def _make_option(self, vtype, order, entry_text, process_type, harga, ptime,
                     dp, supplier):
        """Buat/update VisaOption (key: vtype+order). Return objek jika baris opsi."""
        entry = map_entry(entry_text) if entry_text else "single"
        process_type = (process_type or "").strip()
        ptime = (ptime or "").strip()
        price = parse_price(harga)
        dp = (dp or "").strip()
        # Baris dianggap opsi kalau ada proses/estimasi/harga
        if not (process_type or ptime or price is not None):
            return None
        obj, _ = VisaOption.objects.update_or_create(
            visa_type=vtype, order=order,
            defaults=dict(entry_type=entry, process_type=process_type,
                          processing_time=ptime, price=price, dp=dp,
                          supplier=supplier))
        return obj
