# Baram — Web Platform

> 🟢 **Status: LIVE** di **https://baram.co.id** (HTTPS otomatis via Caddy/Let's Encrypt).
> VPS Biznet Gio (Ubuntu 24.04, hardened) + Docker. Runbook deploy: `DEPLOY.md` · hardening server: `hardening/`.

## 1. Struktur Project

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
├── DEPLOY.md                   # runbook: beli domain/VPS, DNS, deploy, email, backup
├── hardening/                  # dokumentasi + script hardening VPS (gitignored by default)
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

## 2. Data Model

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

## 3. Peta URL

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

## 4. Deploy (ringkas)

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

**Update di VPS (Biznet Gio, 1GB + swap 2GB) — sudah live:**
```bash
cd /home/baramweb/baramweb
git pull
docker compose up -d --build
```

Stack container: `web` (Django + gunicorn) · `db` (Postgres) · `caddy` (reverse proxy + auto-HTTPS).
Lihat `docker-compose.yml`, `Dockerfile`, dan `Caddyfile` untuk detail.
DNS dikelola di **Biznet NEO DNS** (A `@`/`www` → IP VPS), bukan Cloudflare. Langkah lengkap: `DEPLOY.md`.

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

## 5. Status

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
- [x] **Beli domain `baram.co.id` (verified) + VPS Biznet Gio 1GB**
- [x] **VPS di-harden** (SSH key-only, ufw, fail2ban, swap 2GB, auto-update) — `hardening/`
- [x] **DNS (Biznet NEO DNS) → IP VPS** + deploy pertama
- [x] **LIVE di https://baram.co.id dengan HTTPS** (Caddy/Let's Encrypt, apex + www)

**Belum / langkah berikutnya:**
- [ ] Ganti data contoh → **data asli** (layanan Visa/Dokumen + harga, NIB di footer)
- [ ] Email Zoho `info@baram.co.id` + backup Postgres harian
- [ ] Daftar Google Business Profile + Search Console (lihat `SEO.md`)
