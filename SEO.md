# SEO Baram — Panduan & Status

Dokumen ini menjelaskan SEO untuk web Baram: apa itu, apa yang **sudah dipasang di kode**, dan apa yang **harus dikerjakan manual** (di luar web).

---

## 1. Apa itu SEO?

SEO (Search Engine Optimization) = usaha agar web muncul di **halaman 1 Google** saat orang mencari jasa yang kita tawarkan — **tanpa bayar iklan**.

Orang mengetik: *"jasa apostille"*, *"urus visa tanpa ke Jakarta"*, *"legalisasi dokumen kemenlu"*. Google menampilkan web yang dianggap **paling relevan + paling kredibel**. SEO = membuat web Baram jadi "jawaban terbaik" di mata Google.

### Positioning Baram (penting untuk strategi SEO)
Kantor di **Bandung**, tapi target pasar **seluruh Indonesia — terutama luar Jakarta & luar pulau**. Nilai jual utama:
> *Urus visa/apostille/legalisasi dari mana saja, tanpa perlu bolak-balik ke Jakarta. Cukup kirim dokumen — lebih murah dari ongkos tiket + hotel + waktu ke Jakarta.*

Ini berarti SEO Baram punya **dua medan** sekaligus:
- **Local SEO** (Bandung) → untuk klien Bandung/Jawa Barat.
- **National / Content SEO** (seluruh Indonesia) → untuk klien luar pulau yang cari *"urus visa tanpa ke Jakarta"*. Ini medan terbesar Baram.

---

## 2. Empat Pilar SEO

| Pilar | Inti | Kontrol |
|---|---|---|
| **On-Page** | Konten & kata kunci tiap halaman | Penuh (kita) |
| **Technical** | Struktur web agar mudah dibaca Google | Penuh (kode) |
| **Local SEO** | Muncul di pencarian + Maps lokal Bandung | ⭐ ROI tertinggi |
| **Off-Page** | Backlink & reputasi dari luar | Sebagian |

---

## 3. Yang SUDAH Dipasang di Kode ✅

Semua ini sudah aktif di web Django Baram:

| Fitur | Keterangan | Lokasi |
|---|---|---|
| **Mobile-friendly** | Responsive (Tailwind) | semua halaman |
| **HTTPS** | TLS otomatis di produksi | `Caddyfile` |
| **URL rapi** | `/layanan/visa-schengen/` (bukan `?id=12`) | `urls.py` |
| **Halaman per layanan & tour** | Tiap layanan/paket punya URL sendiri | `services`, `tours` |
| **`sitemap.xml`** | Daftar semua halaman untuk Google, auto-update | `/sitemap.xml`, `core/sitemaps.py` |
| **`robots.txt`** | Arahkan crawler, sembunyikan `/admin/` | `/robots.txt` |
| **Title & meta description** | Dinamis per halaman, mengandung kata kunci lokal "Bandung" | `templates/*` block `title`/`desc` |
| **Canonical URL** | Cegah konten duplikat | `base.html` |
| **Open Graph + Twitter Card** | Thumbnail rapi saat link di-share (WA, IG, FB) | `base.html` |
| **Schema `LocalBusiness`** | Beri tahu Google: ini bisnis lokal di Bandung (nama, telp, alamat) | `base.html` |
| **Schema `Service`** | Tiap layanan + harga ditandai terstruktur | `services/detail.html` |
| **Schema `Product`** | Tiap paket tour + harga ditandai terstruktur | `tours/detail.html` |

### Cara pakai / verifikasi
- Sitemap: `https://baram.co.id/sitemap.xml`
- Robots: `https://baram.co.id/robots.txt`
- Tes schema: tempel URL halaman ke [Google Rich Results Test](https://search.google.com/test/rich-results)

> **Catat:** meta title & description tiap layanan/tour ikut nama & deskripsi yang diisi di **panel admin**. Isi deskripsi yang baik (mengandung kata yang dicari orang) = langsung jadi konten SEO.

---

## 4. Yang HARUS Dikerjakan Manual (di luar web) — PENTING

Kode hanya pondasi. Tiga hal ini yang benar-benar mendatangkan klien, dan **harus dikerjakan sendiri**:

> **Catat beda medan:** Google Business Profile (4a) menang untuk pencarian **lokal Bandung**. Tapi untuk klien **luar pulau** (medan terbesar Baram), yang menang adalah **konten** (4d) — karena GBP tidak akan muncul saat orang di Makassar cari *"urus visa dari Makassar"*. Kerjakan keduanya.

### 🥇 4a. Google Business Profile (ROI tertinggi untuk lokal, GRATIS)
Ini yang membuat Baram muncul di **Google Maps + "local pack"** (3 bisnis teratas dengan peta) saat orang cari *"jasa visa bandung"*. Jauh lebih cepat daripada ranking web biasa.

Langkah:
1. Buka [business.google.com](https://business.google.com) → buat profil "Baram".
2. Isi kategori (mis. *Visa consultant*, *Translator*, *Travel agency*), alamat Bandung, nomor **+62 823-1939-1190**, jam buka.
3. **Verifikasi** (via pos/telepon).
4. Upload foto: kantor, tim, logo, contoh hasil.
5. Pastikan **NAP konsisten** (Name, Address, Phone) sama persis dengan di web & Instagram.

### 🥈 4b. Kumpulkan Review Google
Review = faktor trust #1 untuk jasa dokumen/visa. Setelah tiap klien selesai & puas, minta beri ⭐ + komentar singkat. Balas semua review (termasuk yang kurang baik) dengan sopan.

### 🥉 4c. Google Search Console (wajib, gratis)
Agar tahu performa SEO & agar Google cepat meng-index:
1. Buka [search.google.com/search-console](https://search.google.com/search-console).
2. Tambah properti `baram.co.id`, verifikasi (via DNS TXT — bisa lewat registrar/Cloudflare).
3. **Submit sitemap**: masukkan `sitemap.xml`.
4. Pantau kata kunci apa yang membawa pengunjung.

### 🌏 4d. National / Content SEO (medan terbesar Baram)
GBP hanya menang di kota sendiri. Untuk menjangkau **luar pulau**, senjatanya adalah **konten** yang menjawab kata kunci pain-point & per-daerah:

1. **Artikel/landing page per pain-point** — targetkan persis yang mereka ketik:
   - "Cara urus visa Schengen tanpa ke Jakarta"
   - "Apostille ijazah untuk yang di luar Jawa"
   - "Legalisasi dokumen dari luar pulau — cukup kirim dokumen"
2. **Landing page per kota/pulau** (bertahap) — mis. "Jasa urus visa untuk Makassar / Medan / Balikpapan / Papua". Tekankan: tak perlu terbang ke Jakarta, cukup kirim via ekspedisi.
3. **Tonjolkan angka hemat** — bandingkan biaya jasa Baram vs ongkos tiket PP + hotel + waktu ke Jakarta.
4. **FAQ pengiriman dokumen** — "Bagaimana kirim dokumen dari luar kota?", "Apakah dokumen asli aman?", "Berapa lama dari Indonesia timur?".

> Teknis: untuk fase blog/artikel bisa ditambah app `blog` (model Post + sitemap otomatis ikut). Belum dibuat — kabari kalau mau.

---

## 5. Strategi Konten & Kata Kunci

Targetkan kata kunci **niat beli**. Baram punya dua jenis: **nasional/pain-point** (medan utama) dan **lokal Bandung**.

**Nasional / "tanpa ke Jakarta" (prioritas):**

| Kata kunci | Halaman penargetan |
|---|---|
| urus visa tanpa ke Jakarta | artikel / `/layanan/` |
| jasa apostille untuk luar pulau | artikel / `/layanan/apostille/` |
| legalisasi dokumen kirim dari luar kota | artikel / `/layanan/legalisasi/` |
| jasa pengurusan visa schengen | `/layanan/visa-schengen/` |
| penerjemah tersumpah online | `/layanan/terjemahan/` |

**Lokal Bandung (sekunder):**

| Kata kunci | Halaman penargetan |
|---|---|
| apostille ijazah bandung | `/layanan/apostille/` |
| jasa visa bandung | `/layanan/` + Google Business Profile |
| paket tour jepang | `/tour/tour-jepang/` |

Tips:
- Masukkan kata kunci di **judul layanan, deskripsi, dan FAQ** (lewat admin).
- **FAQ = emas SEO** — jawab pertanyaan nyata ("Berapa lama proses visa Schengen?"). Google suka konten yang menjawab pertanyaan.
- Tulis deskripsi layanan yang **informatif & panjang**, bukan satu kalimat.

---

## 6. Rencana Aksi (urut prioritas)

**Dapat klien cepat (lokal):**
1. ☐ **Daftar Google Business Profile** + verifikasi (paling cepat menghasilkan klien Bandung/Jabar)
2. ☐ Minta **review Google** dari tiap klien puas

**Jangkau luar pulau (medan terbesar — jangka menengah):**
3. ☐ Tulis **artikel pain-point**: "urus visa tanpa ke Jakarta", "apostille untuk luar pulau"
4. ☐ Buat **landing page per kota** bertahap (Makassar, Medan, Balikpapan, dll)
5. ☐ Tambah **FAQ pengiriman dokumen** (aman? berapa lama dari Indonesia timur?)

**Pondasi (sekali setel):**
6. ☐ **Google Search Console** + submit `sitemap.xml`
7. ☐ Lengkapi **deskripsi tiap layanan & tour** di admin (kata kunci niat beli)
8. ☐ Daftar di **direktori bisnis** (dapat backlink)
9. ☐ Posting rutin di **@baram.visa / @baram.tour** (dukung reputasi)

---

## 7. Catatan Teknis

- Domain produksi: **`baram.co.id`** (lihat `README.md`). Pastikan HTTPS aktif (Caddy) sebelum submit ke Search Console.
- Setelah live di domain asli, canonical/OG/sitemap otomatis pakai host yang benar (ambil dari request).
- Jangan submit URL preview (tunnel `*.lhr.life`) ke Search Console — hanya domain produksi.
