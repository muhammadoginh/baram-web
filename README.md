# Baram — Web Platform

Situs resmi **Baram**: satu brand, tiga layanan, dua cluster.

| Cluster | Layanan |
|---|---|
| **Dokumen & Imigrasi** | Terjemahan · Apostille · Legalisasi (Instansi, Kementerian & Kedutaan) · Pengurusan Visa |
| **Tour & Travel** | Tour & Travel Arrangement |

---

## 1. Keputusan Strategis

### Satu web, bukan dua
Dipilih **satu website satu brand ("Baram")**, bukan web terpisah `baram visa` / `baram tour`.

**Alasan:**
- **SEO** — satu domain numpuk authority lebih cepat; dua domain bikin ranking kebagi dua.
- **Cross-sell** — klien visa/apostille = calon klien tour paling natural (orang yang ngurus visa = mau ke luar negeri). Satu web menjaga jalur ini.
- **Maintenance & biaya** — satu web, satu hosting, satu update.
- **Brand** — semua recognition masuk ke "Baram", nggak kepecah.

Struktur internal tetap **dipisah per cluster**, jadi kalau nanti salah satu lini meledak, tinggal dipecah ke subdomain (`tour.baram.co.id`) tanpa kehilangan brand.

### Hosting: VPS lokal (bukan PaaS, bukan Hetzner)
Dipilih **Biznet Gio (VPS lokal Indonesia) + Docker Compose**.

- **Target pasar = seluruh Indonesia** → VPS lokal = latency terendah (Hetzner Eropa ~200ms, gugur).
- **Biznet Gio = equilibrium** reliabilitas vs harga: punya fiber backbone sendiri (ISP besar), SLA ~99.9–99.95%, DC Jakarta — tapi harga entry mirip provider termurah.
- Bayar **transfer/QRIS lokal** (tanpa kartu kredit), support Bahasa.
- Postgres jalan di mesin yang sama = gratis (di PaaS, managed DB dihitung terpisah).

| Provider | SLA | Harga entry | Catatan |
|---|---|---|---|
| **Biznet Gio** (1GB) | 99.9–99.95% | **~Rp50rb/bln** | **Pilihan utama** — infra enterprise, harga murah |
| Dewaweb | 99.99% | ~Rp119rb/bln | SLA tertinggi (GCP), tapi mahal — overkill untuk sekarang |
| IDCloudHost | 99.9% | ~Rp48rb/bln | Termurah, operator lebih kecil |

**Spec dipilih: 1GB RAM** (cukup untuk situs brosur traffic kecil). Saat deploy:
- Tambah **swap 1–2GB** (wajib di 1GB — jaga build & lonjakan).
- Gunicorn **2 worker** (sudah diset di `Dockerfile` & `docker-compose.yml`).
- Upgrade ke 2GB gampang (resize) kalau traffic naik / nambah blog.

Deploy & update: `git pull && docker compose up -d --build`.

### Domain, DNS & Email (beli/atur terpisah dari VPS)
VPS cuma kasih **IP**. Tiga ini terpisah:
- **Domain** `baram.co.id` → beli di registrar (Niagahoster/Domainesia/Rumahweb), upload **NIB**.
- **DNS** → **gratis** via **Cloudflare** (DNS cepat + proteksi) atau panel registrar. Arahkan `A @ / A www → IP VPS`.
- **Email** `info@baram.co.id` → **Zoho Mail** (tier gratis), tambah MX record di DNS.

### Backup
Saat deploy: setel **backup Postgres harian** (cron `pg_dump`) — asuransi reliabilitas yang lebih penting dari selisih SLA.

### Stack: Python / Django (bukan JS)
Dipilih **Django** karena **Django Admin** = CMS gratis out-of-the-box: staff kelola paket tour, layanan, harga & inquiry **tanpa ngoding**. Di Next.js, dashboard admin harus dibangun dari nol. SEO aman (server-side render).

### Domain: `baram.co.id` (satu domain)
**Primary & satu-satunya: `baram.co.id`.**

- Domain = nama induk, bukan salah satu layanan — `baramtour.id` akan mematikan lini dokumen/visa.
- `.co.id` dipilih (bukan `.id`) karena **lebih kredibel** untuk jasa dokumen/visa yang jual kepercayaan; butuh **NIB** (sudah dimiliki). Cocok juga untuk email formal `info@baram.co.id`.
- **Keputusan:** cukup satu domain. `baram.id` / domain defensif **di-skip** untuk sekarang (bisa ditambah nanti kalau perlu — tinggal beli domainnya lalu tambah blok redirect di `Caddyfile`).

**DNS** (arahkan ke IP VPS Biznet Gio):
```
A   @     <IP_VPS>
A   www   <IP_VPS>
```
Nameserver boleh lewat Cloudflare (DNS + proteksi gratis). HTTPS otomatis dari Caddy (Let's Encrypt) — tanpa certbot manual.

---

## 2. Struktur Project

Proyek ada di folder **`baramweb/`**. Satu Django project (`baram/`) + 4 app per domain bisnis.

```
baramweb/
│  # ── Konfigurasi root ──
├── manage.py                   # entry-point perintah Django (runserver, migrate, dll)
├── requirements.txt            # daftar dependency Python
├── .env.example                # contoh env; salin ke .env (SECRET_KEY, DB) — .env JANGAN di-commit
├── .gitignore
├── README.md                   # dokumen ini
├── SEO.md                      # panduan & status SEO
│
│  # ── Deploy (produksi) ──
├── Dockerfile                  # image app (Python + gunicorn)
├── docker-compose.yml          # 3 service: web (Django) + db (Postgres) + caddy
├── Caddyfile                   # reverse proxy + HTTPS otomatis + redirect domain
│
│  # ── Project config ──
├── baram/
│   ├── settings/
│   │   ├── base.py             # setting dipakai bersama (apps, db, template, static)
│   │   ├── dev.py              # dev: DEBUG, SQLite, host tunnel/preview
│   │   └── prod.py             # prod: keamanan, HTTPS, cookie secure
│   ├── urls.py                 # URL root: /admin, /sitemap.xml, /robots.txt, + include tiap app
│   ├── wsgi.py                 # entry WSGI (gunicorn → prod)
│   └── asgi.py                 # entry ASGI (async, opsional)
│
│  # ── App: core (halaman umum + data global) ──
├── core/
│   ├── models.py               # SiteSetting (kontak/sosmed, singleton), Testimonial, FAQ
│   ├── admin.py                # admin untuk ketiga model di atas
│   ├── views.py                # home (hero + cluster + unggulan), about
│   ├── urls.py                 # "/", "/tentang/"
│   ├── context_processors.py   # inject `site` (SiteSetting) ke SEMUA template
│   ├── sitemaps.py             # generator sitemap.xml (static + services + tours)
│   ├── migrations/             # 0001 (model awal), 0002 (field sosmed ig_visa/ig_tour)
│   ├── management/commands/
│   │   └── seed_demo.py        # `manage.py seed_demo` → isi data contoh (idempotent)
│   └── templates/core/
│       ├── home.html           # homepage (hero nasional + value prop + unggulan + testimoni)
│       └── about.html
│
│  # ── App: services (cluster Visa & Dokumen — layanan 1 & 2) ──
├── services/
│   ├── models.py               # ServiceCategory, Service (+ get_absolute_url, requirement_list)
│   ├── admin.py                # kategori + Service (inline, prepopulated slug)
│   ├── views.py                # index (semua kategori), detail
│   ├── urls.py                 # "/layanan/", "/layanan/<slug>/"
│   ├── migrations/
│   └── templates/services/
│       ├── index.html          # daftar layanan per kategori
│       └── detail.html         # detail + persyaratan + schema Service + tombol "Ajukan"
│
│  # ── App: tours (cluster Tour & Travel — layanan 3) ──
├── tours/
│   ├── models.py               # TourPackage (+ highlight_list, include_list)
│   ├── admin.py                # thumbnail, list_editable (featured/aktif)
│   ├── views.py                # index, detail
│   ├── urls.py                 # "/tour/", "/tour/<slug>/"
│   ├── migrations/
│   └── templates/tours/
│       ├── index.html
│       └── detail.html         # itinerary + schema Product + tombol "Pesan"
│
│  # ── App: inquiries (lead/form — lintas semua layanan) ──
├── inquiries/
│   ├── models.py               # Inquiry (nama, WA, jenis layanan, status, relasi service/tour)
│   ├── forms.py                # InquiryForm (+ honeypot anti-spam, prefill)
│   ├── admin.py                # inbox: tombol WhatsApp, badge status, action bulk
│   ├── views.py                # create (form kontak, prefill dari ?service=/?tour=)
│   ├── urls.py                 # "/kontak/"
│   ├── migrations/
│   └── templates/inquiries/
│       └── create.html         # form + tombol WhatsApp
│
│  # ── Template & aset global ──
├── templates/
│   ├── base.html               # layout induk: nav, footer, logo, floating WA, SEO meta, schema LocalBusiness
│   └── robots.txt              # template robots.txt (disajikan di /robots.txt)
│
└── static/
    └── img/logo-square.png     # logo (background sudah transparan)
```

### Prinsip penataan
- **Tiap app = satu domain bisnis.** Gampang dipecah ke subdomain nanti (mis. app `tours` → `tour.baram.co.id`) tanpa ubah yang lain.
- **`inquiries` sengaja terpisah** → semua lead (visa & tour) masuk **satu inbox admin** = jalur cross-sell kebaca.
- **`core` = tempat hal global** (pengaturan situs, SEO/sitemap, data contoh, halaman umum). Sitemap taruh di sini, bukan app terpisah — sesuai konvensi Django.
- **Template**: `templates/base.html` induk; tiap app simpan template-nya sendiri di `app/templates/app/`.
- **SQLite** (`db.sqlite3`) dipakai dev; **Postgres** di prod via Docker. Keduanya diatur lewat `DATABASE_URL`.

---

## 3. Data Model

### `services/models.py`
```python
class ServiceCategory(models.Model):      # "Terjemahan", "Apostille", "Legalisasi", "Visa"
    name = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    cluster = models.CharField(max_length=20, choices=[("docs", "Dokumen & Visa")])
    icon = models.CharField(max_length=60, blank=True)
    order = models.PositiveIntegerField(default=0)


class Service(models.Model):              # item konkret di tiap kategori
    category = models.ForeignKey(ServiceCategory, on_delete=models.CASCADE, related_name="services")
    name = models.CharField(max_length=200)   # "Legalisasi Kemenkumham", "Visa Schengen"
    slug = models.SlugField(unique=True)
    short_desc = models.CharField(max_length=300)
    description = models.TextField()
    price_from = models.DecimalField(max_digits=12, decimal_places=0, null=True, blank=True)
    duration = models.CharField(max_length=100, blank=True)   # "3–5 hari kerja"
    requirements = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
```

### `tours/models.py`
Tour = **custom arrangement** (bukan paket harga tetap). Modelnya menyimpan tema/destinasi
per musim sebagai inspirasi; harga diatur sesuai kebutuhan klien (`price_est` opsional).
```python
class TourPackage(models.Model):
    title = models.CharField(max_length=200)          # tema: "Umroh Ramadhan", "Autumn Jepang"
    slug = models.SlugField(unique=True)
    destination = models.CharField(max_length=160)
    season = models.CharField(max_length=120, blank=True)   # "Ramadhan (Mar–Apr)", "Sepanjang tahun"
    duration_hint = models.CharField(max_length=100, blank=True)  # "9–12 hari" (opsional)
    price_est = models.DecimalField(max_digits=12, decimal_places=0, null=True, blank=True)  # opsional
    cover = models.ImageField(upload_to="tours/", blank=True)
    highlights = models.TextField(blank=True)
    description = models.TextField(blank=True)
    includes = models.TextField(blank=True)           # "bisa diatur"
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
```
> Halaman tour menampilkan tema + musim + CTA **"Minta Penawaran"** (bukan tombol beli paket).

### `inquiries/models.py`
```python
class Inquiry(models.Model):
    SERVICE_TYPE = [("docs", "Dokumen/Visa"), ("tour", "Tour"), ("other", "Lainnya")]
    STATUS = [("new", "Baru"), ("contacted", "Dihubungi"), ("process", "Proses"),
              ("done", "Selesai"), ("lost", "Batal")]

    name = models.CharField(max_length=160)
    phone = models.CharField(max_length=40)        # WhatsApp
    email = models.EmailField(blank=True)
    service_type = models.CharField(max_length=10, choices=SERVICE_TYPE)
    related_service = models.ForeignKey("services.Service", null=True, blank=True, on_delete=models.SET_NULL)
    related_tour = models.ForeignKey("tours.TourPackage", null=True, blank=True, on_delete=models.SET_NULL)
    message = models.TextField(blank=True)
    status = models.CharField(max_length=12, choices=STATUS, default="new")
    created_at = models.DateTimeField(auto_now_add=True)
```

### `core/models.py`
- `SiteSetting` — singleton (WA number, alamat, sosmed).
- `Testimonial` — nama, role, rating, is_active.
- `FAQ` — question, answer, cluster, order, is_active.

---

## 4. Peta URL

| Path | View | Isi |
|---|---|---|
| `/` | `core.home` | hero + 2 cluster + layanan unggulan + tour featured |
| `/layanan/` | `services.index` | semua kategori dokumen & visa |
| `/layanan/<slug>/` | `services.detail` | detail + tombol "Ajukan" (prefill `service_type=docs`) |
| `/tour/` | `tours.index` | list paket |
| `/tour/<slug>/` | `tours.detail` | itinerary + "Pesan" (prefill `service_type=tour`) |
| `/kontak/` | `inquiries.create` | form + WhatsApp |
| `/admin/` | Django admin | staff kelola semua **tanpa ngoding** |

---

## 5. Deploy (ringkas)

**`requirements.txt`**
```
Django==5.1.*
gunicorn==23.*
psycopg[binary]==3.2.*
dj-database-url==2.*
python-dotenv==1.*
whitenoise==6.*
Pillow==11.*
```

**Jalankan di VPS (Biznet Gio, 1GB + swap):**
```bash
git pull
docker compose up -d --build
```

Stack container: `web` (Django + gunicorn) · `db` (Postgres) · `caddy` (reverse proxy + auto-HTTPS).
Lihat `docker-compose.yml`, `Dockerfile`, dan `Caddyfile` untuk detail.

**`.env`** (contoh — jangan di-commit):
```
DEBUG=0
SECRET_KEY=ganti-pakai-random-panjang
ALLOWED_HOSTS=baram.co.id,www.baram.co.id
POSTGRES_DB=baram
POSTGRES_USER=baram
POSTGRES_PASSWORD=ganti-password-kuat
DATABASE_URL=postgresql://baram:ganti-password-kuat@db:5432/baram
```

---

## 6. Status

**Sudah jadi:**
- [x] Keputusan arsitektur (1 web `baram.co.id`, VPS lokal Biznet Gio, Django)
- [x] Scaffold project Django lengkap (4 app, settings `base/dev/prod`)
- [x] Data model + migrasi (services, tours custom, inquiries, core)
- [x] Admin siap pakai staff (inbox inquiry, WA link, badge status)
- [x] Semua view + template (home, layanan, tour, kontak, about)
- [x] Docker + Caddy config (1GB-ready: 2 worker)
- [x] Logo (transparan), floating WhatsApp, sosmed footer
- [x] Technical SEO (sitemap, robots, schema, meta) — lihat `SEO.md`
- [x] Positioning nasional ("tanpa ke Jakarta") + tour custom arrangement
- [x] Data contoh (`manage.py seed_demo`)

**Belum / langkah berikutnya:**
- [ ] Ganti data contoh → **data asli** (layanan Visa/Dokumen + harga)
- [ ] Beli: domain `baram.co.id` (NIB) + VPS Biznet Gio 1GB
- [ ] Setel DNS (Cloudflare → IP VPS) + email Zoho
- [ ] Deploy pertama ke VPS + swap + backup Postgres harian
- [ ] Daftar Google Business Profile + Search Console (lihat `SEO.md`)
