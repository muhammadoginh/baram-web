# Deploy & Setup — Baram

Runbook pembelian, konfigurasi, keamanan, dan deploy ke produksi.
Arsitektur & keputusan desain ada di `README.md`. SEO ada di `SEO.md`.

> ⚠️ **Jangan simpan password/secret di file ini** (atau di git). Catat kredensial
> di password manager. File ini cuma langkah & keputusan.

---

## 1. Yang dibeli & akun

| Item | Pilihan | Status |
|---|---|---|
| **Domain** | `baram.co.id` @ Biznet (NEO Domain), 1 tahun | ✅ **Active — verifikasi `.co.id` LOLOS** |
| **VPS** | Biznet Gio **NEO Lite XS 1.1** (1 vCPU, 1GB RAM, 60GB), **West Java**, **Ubuntu 24.04 LTS**, billing **tahunan** (promo `NEOLITEDISC26`) | ✅ **Active — IP `139.190.98.155`** |
| **DNS** | Biznet **NEO DNS** (gratis, bawaan domain) — Cloudflare tidak dipakai | ✅ Active (record belum diisi) |
| **Email** | Zoho Mail `info@baram.co.id` (Forever Free) | 🟡 user aktif · MX/SPF live · **DKIM nunggu propagate** |

**Server sudah di-harden + Docker siap** — lihat [`hardening/README.md`](hardening/README.md). Tinggal: arahkan DNS → deploy.

**Aturan akun (semua aset):**
- Daftar pakai **email CV: `cv.wisatabahagia@gmail.com`** (bukan email pribadi).
- **Aktifkan 2FA** di tiap akun (IDwebhost, Biznet, Cloudflare, Zoho).
- Nama legal badan usaha (persis dokumen): **`CV. WISATA BAHAGIA`** + NIB.

**Promo Biznet NEO Lite:** bulanan `NEOLITEDISC15` (−15%) · tahunan `NEOLITEDISC26` (−26%).

---

## 2. Dokumen `.co.id` (sudah diupload)

| Slot | Isi |
|---|---|
| 1. KTP Penanggung Jawab | KTP pengurus (nama ada di Akta) |
| 2. SIUP/TDP/Akta | `AKTA CV WISATA BAHAGIA_compressed.pdf` (dikompres ke 1.55MB, batas 2MB) |
| 3. Merk/Hak Paten | **dikosongkan** — "Baram" bukan merek terkenal milik pihak lain |

Utilitas kompres PDF: `scripts/compress_pdf.py` (`python scripts/compress_pdf.py file.pdf --max-mb 2`).

---

## 3. Keamanan server (hardening)

Ubuntu aman, tapi keamanan = cara setel. Yang dilakukan saat deploy:

- [ ] **SSH**: pakai SSH key, matikan login root via password (`PermitRootLogin prohibit-password`, `PasswordAuthentication no`)
- [ ] **Firewall (ufw)**: hanya buka **22 (SSH), 80 (HTTP), 443 (HTTPS)**, tutup sisanya
- [ ] **fail2ban**: blokir brute-force SSH
- [ ] **Auto update**: `unattended-upgrades` untuk patch keamanan
- [ ] **Swap 1–2GB**: wajib di VPS 1GB (jaga build & lonjakan)
- [ ] **Non-root user** untuk operasional; Docker isolasi app
- [ ] **HTTPS**: otomatis via Caddy (Let's Encrypt)

> Saat bikin VPS: set **password root kuat** (atau SSH key) — catat di password manager, jangan yang gampang ditebak.

---

## 4. Langkah deploy (setelah domain aktif + VPS ada IP)

**Prasyarat:** domain `baram.co.id` sudah verified, VPS menyala, punya **IP publik** + akses SSH.

### 4a. DNS (Biznet NEO DNS)
Di dashboard Biznet → domain `baram.co.id` → **DNS Manager**, tambah record:
```
A   @     139.190.98.155
A   www   139.190.98.155
```
Pakai NEO DNS bawaan Biznet — tidak perlu Cloudflare. Propagasi biasanya beberapa menit s/d 1 jam.

### 4b. Siapkan server
```bash
# di VPS (Ubuntu 24.04)
sudo apt update && sudo apt -y upgrade
sudo apt -y install docker.io docker-compose-plugin git ufw fail2ban
# swap 2GB
sudo fallocate -l 2G /swapfile && sudo chmod 600 /swapfile
sudo mkswap /swapfile && sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
# firewall
sudo ufw allow 22 && sudo ufw allow 80 && sudo ufw allow 443 && sudo ufw --force enable
```

### 4c. Ambil kode & konfigurasi
```bash
git clone https://github.com/muhammadoginh/baram-web.git
cd baramweb
cp .env.example .env
nano .env   # isi SECRET_KEY (acak panjang), password DB, ALLOWED_HOSTS=baram.co.id,www.baram.co.id
```

### 4d. Jalankan
```bash
docker compose up -d --build
# bikin admin
docker compose exec web python manage.py createsuperuser
# (opsional) data contoh
docker compose exec web python manage.py seed_demo
```
Caddy otomatis terbitkan **HTTPS** untuk `baram.co.id`.

### 4d-2. Data destinasi & visa (12 negara)
Model destinasi + visa diisi dari price list Excel B2B. **File Excel berisi harga — JANGAN commit** (repo publik; sudah di `.gitignore`). Salin manual ke server lalu import:
```bash
# dari lokal: kirim Excel ke server (sekali)
scp -i ~/.ssh/baram_vps "UPDATED_HARGA VISA ....xlsx" baramweb@<IP>:/tmp/visa.xlsx

# di server (migrate sudah jalan otomatis saat container start)
docker compose cp /tmp/visa.xlsx web:/tmp/visa.xlsx   # atau mount
docker compose exec web python manage.py import_visa /tmp/visa.xlsx --reset
docker compose exec web python manage.py seed_destinations   # tagline + Sewa Van Korea
# hapus Excel dari server setelah import
```
> **Harga TIDAK ditampilkan ke publik** — tersimpan sebagai field internal (admin-only).
> Halaman visa publik hanya menampilkan jenis/entry/estimasi + CTA konsultasi.

### 4e. Verifikasi
- Buka `https://baram.co.id` → situs live, gembok HTTPS
- `https://baram.co.id/admin/` → login, isi konten asli + NIB

---

## 5. Email `@baram.co.id` (Zoho Mail — Forever Free)

Plan gratis: 1 domain, 5 user, 5GB/user, **webmail/app only** (IMAP/POP/ActiveSync tidak ada).
DNS diatur di **Biznet NEO DNS** (bukan Cloudflare).

1. Daftar Zoho Mail (Forever Free), tambahkan domain `baram.co.id`, verifikasi via TXT.
2. Buat user `info@baram.co.id`.
3. Tambah 4 record di **Biznet NEO DNS** sesuai instruksi Zoho:

   | Tipe | Host | Nilai |
   |---|---|---|
   | TXT | `@` | `zoho-verification=zb47268439.zmverify.zoho.com` |
   | MX | `@` | `mx.zoho.com` (prio 10), `mx2.zoho.com` (20), `mx3.zoho.com` (50) |
   | TXT (SPF) | `@` | `v=spf1 include:zohomail.com include:zoho.com ~all` |
   | TXT (DKIM) | `zmail._domainkey` | `v=DKIM1; k=rsa; p=…` (ambil value dari Zoho DKIM) |

4. Klik **Verify** di Zoho setelah record propagate (bisa 30 menit–beberapa jam).
5. Update email publik di web via admin (Pengaturan Situs).

**Status (per setup):** verifikasi TXT ✅ · MX ✅ · SPF ✅ · **DKIM ❌ belum kebaca** —
pastikan record `zmail._domainkey` benar-benar ter-save di Biznet (host tanpa domain,
value tanpa tanda kutip), lalu tunggu propagate & klik Verify.

**Cek propagate sendiri** (dari mesin mana pun):
```bash
# ganti sesuai yang mau dicek; DKIM harus balikin v=DKIM1...
dig +short TXT zmail._domainkey.baram.co.id
dig +short MX baram.co.id
```

---

## 6. Backup

- [ ] **Backup Postgres harian** via cron `pg_dump` (asuransi > selisih SLA).
  ```bash
  # contoh cron harian (disetel saat deploy)
  0 2 * * * docker compose -f /path/baramweb/docker-compose.yml exec -T db \
    pg_dump -U baram baram | gzip > /backup/baram_$(date +\%F).sql.gz
  ```
- [ ] Simpan salinan backup ke lokasi lain (mis. Storage Biznet / unduh berkala).

---

## 7. Setelah live (SEO — lihat SEO.md)

- [ ] **Google Business Profile** (business.google.com) — alamat Bandung + WA, verifikasi
- [ ] **Google Search Console** — submit `https://baram.co.id/sitemap.xml`
- [ ] Minta **review Google** dari klien
- [ ] Isi konten asli: layanan Visa/Dokumen + harga, tema tour, NIB di footer

---

## 8. Checklist ringkas

**Beli & verifikasi**
- [x] Domain `baram.co.id` — Active (verifikasi `.co.id` lolos)
- [x] VPS Biznet NEO Lite XS 1.1 (Ubuntu 24.04, West Java) — IP `139.190.98.155`
- [ ] Zoho (gratis, email CV + 2FA) — DNS pakai NEO DNS Biznet

**Deploy**
- [x] Harden server (SSH key-only, ufw, fail2ban, swap 2GB, auto-update, Docker) — [`hardening/`](hardening/README.md)
- [ ] DNS `baram.co.id` → `139.190.98.155`
- [ ] `docker compose up -d --build` → HTTPS live
- [ ] superuser + konten asli
- [ ] Email Zoho + backup harian

**Growth**
- [ ] Google Business Profile + Search Console + review
