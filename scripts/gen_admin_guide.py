#!/usr/bin/env python3
"""Generate PDF panduan isi konten lewat Django Admin Baram.

Pakai:
    .venv/bin/python scripts/gen_admin_guide.py
Output: Panduan-Isi-Konten-Admin-Baram.pdf (di root project)

Butuh: reportlab
"""
import os
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph,
                                Spacer, Table, TableStyle, KeepTogether, ListFlowable,
                                ListItem)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily

# ── Font DejaVu (glyph lengkap: ✓ → ☐ • dll) ──
_DV = "/usr/share/fonts/truetype/dejavu"
pdfmetrics.registerFont(TTFont("DejaVu", f"{_DV}/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DejaVu-Bold", f"{_DV}/DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DejaVu-Oblique", f"{_DV}/DejaVuSans-Oblique.ttf"))
pdfmetrics.registerFont(TTFont("DejaVuMono", f"{_DV}/DejaVuSansMono.ttf"))
registerFontFamily("DejaVu", normal="DejaVu", bold="DejaVu-Bold",
                   italic="DejaVu-Oblique", boldItalic="DejaVu-Bold")

# ── Palet (match website) ──
NAVY = colors.HexColor("#1a3a6b")
NAVY_LT = colors.HexColor("#eef2f8")
INK = colors.HexColor("#1f2933")
MUTE = colors.HexColor("#64748b")
LINE = colors.HexColor("#d7dee8")
TIP_BG = colors.HexColor("#ecfdf5")
TIP_BD = colors.HexColor("#10b981")
WARN_BG = colors.HexColor("#fff7ed")
WARN_BD = colors.HexColor("#f59e0b")
CODE_BG = colors.HexColor("#f1f5f9")

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "Panduan-Isi-Konten-Admin-Baram.pdf")

# ── Styles ──
ss = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontName="DejaVu-Bold",
                    fontSize=15, textColor=NAVY, spaceBefore=16, spaceAfter=6, leading=19)
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontName="DejaVu-Bold",
                    fontSize=11.5, textColor=INK, spaceBefore=10, spaceAfter=4, leading=15)
BODY = ParagraphStyle("Body", parent=ss["Normal"], fontName="DejaVu",
                      fontSize=9.5, textColor=INK, leading=14, spaceAfter=4, alignment=TA_LEFT)
SMALL = ParagraphStyle("Small", parent=BODY, fontSize=8.5, textColor=MUTE, leading=12)
CELL = ParagraphStyle("Cell", parent=BODY, fontSize=8.8, leading=12, spaceAfter=0)
CELLH = ParagraphStyle("CellH", parent=CELL, fontName="DejaVu-Bold", textColor=colors.white)
CELLB = ParagraphStyle("CellB", parent=CELL, fontName="DejaVu-Bold", textColor=NAVY)
CODE = ParagraphStyle("Code", parent=BODY, fontName="DejaVuMono", fontSize=8.6,
                      textColor=INK, leading=12, backColor=CODE_BG,
                      borderPadding=(5, 6, 5, 6), spaceBefore=3, spaceAfter=6)
LEADC = ParagraphStyle("Lead", parent=BODY, fontSize=10, textColor=MUTE, leading=14)


def P(t, s=BODY):
    return Paragraph(t, s)


def section(num, title):
    """Judul section dengan nomor dalam kotak navy."""
    tbl = Table([[P(str(num), ParagraphStyle("N", parent=H1, textColor=colors.white,
                                              alignment=1, spaceBefore=0, spaceAfter=0)),
                  P(title, ParagraphStyle("T", parent=H1, spaceBefore=0, spaceAfter=0))]],
                colWidths=[1.0 * cm, None])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), NAVY),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (0, 0), 0),
        ("RIGHTPADDING", (0, 0), (0, 0), 0),
        ("TOPPADDING", (0, 0), (0, 0), 4), ("BOTTOMPADDING", (0, 0), (0, 0), 4),
        ("LEFTPADDING", (1, 0), (1, 0), 8),
        ("LINEBELOW", (1, 0), (1, 0), 1.2, NAVY),
    ]))
    return KeepTogether([Spacer(1, 6), tbl, Spacer(1, 4)])


def fieldtable(rows, headers=("Field", "Isi / Artinya", "Contoh")):
    data = [[P(h, CELLH) for h in headers]]
    for r in rows:
        data.append([P(r[0], CELLB), P(r[1], CELL), P(r[2], CELL)])
    t = Table(data, colWidths=[3.6 * cm, 7.6 * cm, 5.3 * cm], repeatRows=1)
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("LINEBELOW", (0, 0), (-1, -1), 0.5, LINE),
        ("LINEAFTER", (0, 0), (-2, -1), 0.5, LINE),
        ("BOX", (0, 0), (-1, -1), 0.6, LINE),
    ]
    for i in range(1, len(data)):
        if i % 2 == 0:
            style.append(("BACKGROUND", (0, i), (-1, i), NAVY_LT))
    t.setStyle(TableStyle(style))
    return t


def callout(title, body_flowables, bg, bd):
    inner = [P(f"<b>{title}</b>", ParagraphStyle("CT", parent=BODY, textColor=bd,
                                                 fontName="DejaVu-Bold", spaceAfter=3))]
    inner += body_flowables
    t = Table([[inner]], colWidths=[None])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("LINEBEFORE", (0, 0), (0, -1), 3, bd),
        ("BOX", (0, 0), (-1, -1), 0.4, bd),
        ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return KeepTogether([Spacer(1, 3), t, Spacer(1, 4)])


def tip(title, *lines):
    return callout(title, [P(l) for l in lines], TIP_BG, TIP_BD)


def warn(title, *lines):
    return callout(title, [P(l) for l in lines], WARN_BG, WARN_BD)


def bullets(items):
    return ListFlowable(
        [ListItem(P(i), leftIndent=6, value="•") for i in items],
        bulletType="bullet", bulletColor=NAVY, bulletFontSize=8,
        leftIndent=12, spaceBefore=1, spaceAfter=4,
    )


# ── Page frame + header/footer ──
def on_page(canvas, doc):
    canvas.saveState()
    w, h = A4
    # footer line
    canvas.setStrokeColor(LINE)
    canvas.setLineWidth(0.5)
    canvas.line(2 * cm, 1.4 * cm, w - 2 * cm, 1.4 * cm)
    canvas.setFont("DejaVu", 7.5)
    canvas.setFillColor(MUTE)
    canvas.drawString(2 * cm, 1.0 * cm, "Baram — Panduan Isi Konten Admin")
    canvas.drawRightString(w - 2 * cm, 1.0 * cm, f"Halaman {doc.page}")
    canvas.restoreState()


def build():
    doc = BaseDocTemplate(OUT, pagesize=A4,
                          leftMargin=2 * cm, rightMargin=2 * cm,
                          topMargin=1.8 * cm, bottomMargin=1.9 * cm,
                          title="Panduan Isi Konten Admin — Baram",
                          author="Baram")
    frame = Frame(doc.leftMargin, doc.bottomMargin,
                  doc.width, doc.height, id="main")
    doc.addPageTemplates([PageTemplate(id="all", frames=[frame], onPage=on_page)])

    S = []

    # ── COVER HEADER ──
    cover = Table([[
        [P("PANDUAN ISI KONTEN WEBSITE", ParagraphStyle(
            "CoverT", parent=H1, fontSize=20, textColor=colors.white,
            spaceBefore=0, spaceAfter=4, leading=24)),
         P("Mengelola konten Baram lewat Admin Dashboard — tanpa ngoding",
           ParagraphStyle("CoverS", parent=BODY, fontSize=10.5,
                          textColor=colors.HexColor("#c7d6ee"), leading=15)),
         Spacer(1, 6),
         P("baram.co.id/admin/  &nbsp;&bull;&nbsp;  CV. WISATA BAHAGIA",
           ParagraphStyle("CoverM", parent=BODY, fontSize=8.5,
                          textColor=colors.HexColor("#9fb6d8")))]
    ]], colWidths=[None])
    cover.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("LEFTPADDING", (0, 0), (-1, -1), 18), ("RIGHTPADDING", (0, 0), (-1, -1), 18),
        ("TOPPADDING", (0, 0), (-1, -1), 18), ("BOTTOMPADDING", (0, 0), (-1, -1), 18),
    ]))
    S.append(cover)
    S.append(Spacer(1, 10))
    S.append(P("Dokumen ini memandu kamu (atau tim/admin) mengisi konten asli Baram: "
               "pengaturan situs, layanan Visa &amp; Dokumen, tour, testimoni, dan FAQ. "
               "Setiap perubahan di Admin <b>langsung tampil</b> di website — "
               "tidak perlu deploy ulang.", LEADC))

    # ── KONVENSI ──
    S.append(section(0, "Aturan main (baca dulu, hemat waktu)"))
    S.append(tip(
        "7 konvensi penting di seluruh form Admin",
        "<b>Slug</b> — terisi OTOMATIS dari nama/judul. Biarkan saja, jangan diutak-atik.",
        "<b>Harga</b> — ketik ANGKA saja tanpa titik/Rp (mis. <font face='DejaVuMono'>1500000</font>). "
        "Kosongkan kalau mau tampil “harga sesuai kebutuhan”.",
        "<b>Field “satu per baris”</b> (Persyaratan, Highlights, Bisa diatur) — "
        "tiap poin ditulis di baris baru (Enter), bukan dipisah koma.",
        "<b>Order</b> — angka urutan tampil. Kecil = muncul lebih dulu (0,1,2…).",
        "<b>Aktif / centang</b> — kalau dicentang, konten tampil di web. Hilangkan centang untuk sembunyikan.",
        "<b>Simpan</b> — tombol hijau “Simpan” di kanan bawah form.",
        "<b>Foto</b> — unggah file gambar; usahakan ringan (&lt; 300 KB) biar web cepat.",
    ))

    # ── 1. LOGIN ──
    S.append(section(1, "Masuk ke Admin"))
    S.append(bullets([
        "Buka <b>https://baram.co.id/admin/</b>",
        "Login pakai <b>username &amp; password</b> admin (dibuat lewat perintah "
        "<font face='DejaVuMono'>createsuperuser</font>).",
        "Setelah masuk, menu di kiri: <b>Pengaturan Situs, Kategori Layanan, Layanan, "
        "Tour (Custom), Testimoni, FAQ, Inquiry</b>.",
    ]))
    S.append(warn("Keamanan",
                  "Kalau password admin masih sederhana, ganti lewat menu "
                  "<b>Users → (akun) → Ubah password</b>. Jangan dibagikan sembarangan."))

    # ── 2. PENGATURAN SITUS ──
    S.append(section(2, "Pengaturan Situs (isi sekali)"))
    S.append(P("Data brand &amp; kontak yang dipakai di seluruh halaman "
               "(header, footer, tombol WhatsApp, schema SEO). Cukup diisi sekali.", BODY))
    S.append(fieldtable([
        ("Nama brand", "Nama tampil brand", "Baram"),
        ("Badan hukum", "Entitas legal (muncul di footer)", "CV. WISATA BAHAGIA"),
        ("NIB", "Nomor Induk Berusaha (tampil di footer; kosong = baris NIB disembunyikan)", "1234567890123"),
        ("Tagline", "Slogan singkat", "Dokumen, Visa &amp; Tour dalam satu partner"),
        ("Nomor WhatsApp", "Format 62 tanpa tanda +", "6282319391190"),
        ("Email", "Email publik", "info@baram.co.id"),
        ("Phone", "No. telpon tampil", "+62 823-1939-1190"),
        ("Address", "Alamat / kota", "Bandung, Indonesia"),
        ("IG/Threads Visa", "Handle tanpa @", "baram.visa"),
        ("IG/Threads Tour", "Handle tanpa @", "baram.tour"),
        ("Facebook", "URL halaman FB (opsional)", "https://fb.com/…"),
    ]))
    S.append(tip("Efeknya",
                 "Nomor WhatsApp yang diisi langsung <b>mengaktifkan tombol WA melayang</b> + "
                 "link WA di footer. Isi <b>NIB</b> biar kredibilitas badan usaha tampil di footer."))

    # ── 3. KATEGORI LAYANAN ──
    S.append(section(3, "Kategori Layanan"))
    S.append(P("Kategori = kelompok besar layanan dokumen/visa. "
               "Contoh: Terjemahan, Apostille, Legalisasi, Visa.", BODY))
    S.append(fieldtable([
        ("Nama", "Nama kategori", "Visa"),
        ("Slug", "Otomatis dari nama", "visa"),
        ("Cluster", "Pilih “Dokumen &amp; Visa”", "Dokumen &amp; Visa"),
        ("Deskripsi", "Penjelasan singkat (opsional)", "Pengurusan visa berbagai negara"),
        ("Ikon", "Emoji / nama ikon (opsional)", "(kosong)"),
        ("Order", "Urutan tampil", "4"),
    ]))
    S.append(tip("Cara cepat",
                 "Dari halaman <b>ubah Kategori</b>, kamu bisa langsung menambah beberapa "
                 "<b>Layanan</b> sekaligus (form inline di bawah) tanpa pindah halaman."))

    # ── 4. LAYANAN ──
    S.append(section(4, "Layanan (yang paling penting)"))
    S.append(P("Item konkret di tiap kategori — inilah yang dilihat &amp; dipesan calon klien. "
               "Form terbagi 3 bagian:", BODY))
    S.append(P("<b>Bagian “Utama”</b>", H2))
    S.append(fieldtable([
        ("Kategori", "Pilih kategori induk", "Visa"),
        ("Nama", "Nama layanan yang jelas", "Visa Schengen"),
        ("Slug", "Otomatis", "visa-schengen"),
        ("Order", "Urutan dalam kategori", "0"),
        ("Aktif", "Centang biar tampil", "✓"),
    ]))
    S.append(P("<b>Bagian “Konten”</b>", H2))
    S.append(fieldtable([
        ("Deskripsi singkat", "Ringkasan 1 kalimat (maks 300) — muncul di kartu &amp; jadi deskripsi di Google",
         "Pengurusan visa kunjungan ke negara-negara Schengen, dibantu sampai selesai."),
        ("Deskripsi", "Penjelasan lengkap", "Proses, cakupan, dsb."),
        ("Persyaratan", "Satu syarat per baris", "Paspor min. 6 bulan<br/>Foto<br/>Bukti keuangan<br/>Itinerary"),
    ]))
    S.append(P("<b>Bagian “Harga &amp; Estimasi”</b>", H2))
    S.append(fieldtable([
        ("Harga mulai", "Angka saja tanpa titik/Rp. Kosong = tidak tampil harga", "1500000"),
        ("Estimasi waktu", "Rentang waktu proses", "10–15 hari kerja"),
    ]))
    S.append(tip("SEO kecil tapi penting",
                 "<b>Deskripsi singkat</b> jadi teks yang muncul di hasil pencarian Google. "
                 "Tulis natural + sisipkan kata kunci &amp; kota, mis. "
                 "“Jasa pengurusan visa Schengen dari Bandung, dibantu sampai approve.”"))

    # ── 5. TOUR ──
    S.append(section(5, "Tour (Custom)"))
    S.append(P("Tour Baram = <b>custom arrangement</b> (bukan paket harga kaku). Entri di sini "
               "adalah tema/destinasi per musim sebagai inspirasi; harga diatur sesuai kebutuhan klien.", BODY))
    S.append(fieldtable([
        ("Judul / Tema", "Nama tema tour", "Umroh Ramadhan"),
        ("Destinasi", "Kota/negara", "Makkah – Madinah"),
        ("Cover", "Foto sampul (unggah, &lt; 300 KB)", "(file gambar)"),
        ("Musim / Periode", "Kapan cocoknya", "Ramadhan (Mar–Apr)"),
        ("Estimasi durasi", "Lama perjalanan (opsional)", "9–12 hari"),
        ("Estimasi mulai", "Angka / KOSONGKAN utk “sesuai kebutuhan”", "(kosong)"),
        ("Highlights", "Poin menarik — satu per baris", "Hotel dekat Masjidil Haram<br/>Pembimbing berpengalaman"),
        ("Bisa diatur", "Yang bisa disesuaikan — satu per baris", "Tiket pesawat<br/>Hotel<br/>Itinerary"),
        ("Tampil unggulan", "Centang = muncul di homepage", "✓"),
        ("Aktif", "Centang biar tampil", "✓"),
    ]))
    S.append(tip("Perilaku di web",
                 "Kalau <b>Estimasi mulai dikosongkan</b>, halaman tour tampil "
                 "“harga sesuai kebutuhan” + tombol <b>“Minta Penawaran”</b>. "
                 "Centang <b>Tampil unggulan</b> untuk menonjolkan di beranda."))

    # ── 6. TESTIMONI ──
    S.append(section(6, "Testimoni"))
    S.append(fieldtable([
        ("Nama", "Nama klien", "Andi Pratama"),
        ("Peran", "Konteks singkat", "Klien Visa Schengen"),
        ("Kutipan", "Isi testimoni", "Visa saya beres tanpa ribet, dibimbing dari awal."),
        ("Rating", "Angka 1–5", "5"),
        ("Order", "Urutan", "0"),
        ("Aktif", "Centang biar tampil", "✓"),
    ]))
    S.append(warn("Wajib asli!",
                  "Website sudah LIVE &amp; publik. Isi <b>hanya testimoni nyata</b> dari klien "
                  "yang benar-benar ada — jangan karangan. Minta izin klien sebelum menampilkan nama."))

    # ── 7. FAQ ──
    S.append(section(7, "FAQ"))
    S.append(fieldtable([
        ("Pertanyaan", "Pertanyaan yang sering muncul", "Berapa lama proses visa?"),
        ("Jawaban", "Jawaban singkat &amp; jelas", "Umumnya 5–15 hari kerja tergantung negara."),
        ("Cluster", "Umum / Dokumen &amp; Visa / Tour", "Dokumen &amp; Visa"),
        ("Order", "Urutan", "0"),
        ("Aktif", "Centang biar tampil", "✓"),
    ]))

    # ── 8. INQUIRY ──
    S.append(section(8, "Inbox Lead (Inquiry)"))
    S.append(P("Semua pengunjung yang mengisi form kontak di web <b>masuk ke sini otomatis</b> — "
               "ini CRM mini kamu. Pantau tiap hari.", BODY))
    S.append(bullets([
        "Kolom: <b>Nama</b>, <b>WhatsApp</b> (klik → langsung buka chat), <b>Jenis</b>, "
        "<b>Terkait</b> (layanan/tour), <b>Status</b> (badge warna), <b>Tanggal</b>.",
        "Alur status: <b>Baru → Dihubungi → Proses → Selesai</b> (atau <b>Batal</b>).",
        "Pilih beberapa lead → pakai <b>Action</b>: “Tandai: Dihubungi” / “Tandai: Selesai”.",
    ]))

    # ── 9. CHECKLIST ──
    S.append(section(9, "Checklist konten minimal (sebelum promosi)"))
    chk = [
        "Pengaturan Situs: NIB + semua kontak terisi",
        "Minimal 3–4 Kategori + Layanan (nama, deskripsi singkat, harga/estimasi)",
        "Minimal 2–3 tema Tour (judul, destinasi, highlights, foto cover)",
        "Testimoni asli (kalau sudah ada klien) — boleh dikosongkan dulu",
        "3–5 FAQ umum",
        "Cek tampilan di HP: buka baram.co.id, pastikan tombol WhatsApp muncul",
    ]
    S.append(ListFlowable(
        [ListItem(P(c), leftIndent=6, value="☐") for c in chk],
        bulletType="bullet", bulletColor=NAVY, bulletFontName="DejaVu",
        bulletFontSize=11, leftIndent=14, spaceBefore=2, spaceAfter=3))

    S.append(Spacer(1, 6))
    S.append(callout(
        "Ingat: konten vs kode",
        [P("Mengubah <b>konten</b> (teks, harga, foto, testimoni) cukup lewat Admin — "
           "langsung live, tidak perlu apa-apa lagi."),
         P("Mengubah <b>kode/tampilan</b> (layout, warna) butuh update kode: "
           "<font face='DejaVuMono'>git pull &amp;&amp; docker compose up -d --build</font> di server. "
           "Untuk itu hubungi developer.")],
        NAVY_LT, NAVY))

    doc.build(S)
    print("OK ->", OUT, f"({os.path.getsize(OUT)//1024} KB)")


if __name__ == "__main__":
    build()
