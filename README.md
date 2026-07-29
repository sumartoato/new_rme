# Rekam Medis Elektronik (RME / EMR)

Aplikasi Rekam Medis Elektronik berbasis **Python (FastAPI)** dan **PostgreSQL**.

Spesifikasi lengkap yang diminta mencakup 32 modul rumah sakit skala enterprise
(HIS penuh: rawat jalan, IGD, rawat inap, ICU, farmasi, LIS, RIS/PACS, OK,
billing, akuntansi, BPJS/SATUSEHAT, portal pasien, mobile app, AI, dsb).
Implementasi saat ini adalah **Phase 1 (MVP)** sesuai roadmap pada spesifikasi,
dibangun dengan arsitektur yang bersih dan mudah diperluas untuk Phase 2-4.

## Modul yang sudah diimplementasikan (Phase 1)

| Modul | Cakupan |
|---|---|
| **Master Data** | Pasien, Dokter, Perawat, Poli, Ruangan/Bed, Kelas Perawatan, ICD-10, ICD-9-CM, Obat, Tarif |
| **Pendaftaran** | Registrasi pasien baru/lama, generate No. RM & No. Registrasi otomatis |
| **Appointment & Antrian** | Booking jadwal dokter, nomor antrian per poli, panggil/selesai |
| **Rawat Jalan & EMR** | Anamnesis, Tanda Vital (dengan kalkulasi BMI otomatis), SOAP Note, Diagnosis (ICD-10), Tindakan, Resep, Rujukan, Timeline riwayat pasien |
| **Farmasi** | Resep elektronik, validasi resep, dispensing dengan potong stok otomatis, mutasi stok, deteksi stok menipis |
| **Billing & Kasir** | Invoice (item konsultasi/tindakan/obat/lab/kamar), pembayaran multi-cara, status unpaid/partial/paid |
| **Dashboard & Laporan** | Ringkasan total pasien, kunjungan hari ini, pendapatan, antrian aktif, BOR (Bed Occupancy Rate), stok obat menipis |
| **Administrasi Sistem** | User management, Role-Based Access Control (RBAC), autentikasi JWT |

Modul Phase 2-4 (Rawat Inap penuh, IGD, Laboratorium/LIS, Radiologi/RIS-PACS,
Kamar Operasi, ICU, Maternitas, Inventory & Purchasing, Asset Management,
Akuntansi, BPJS/SATUSEHAT, Portal Pasien, Mobile App, Telemedicine, AI Healthcare)
**belum diimplementasikan** — skema database dan arsitektur modul (routers/
models/schemas terpisah per domain) sudah dirancang agar modul-modul tersebut
bisa ditambahkan secara inkremental tanpa merombak fondasi yang ada.

## Arsitektur

```
app/
  core/         # config, database session, JWT security, auth/RBAC dependency
  models/       # SQLAlchemy ORM models (37 tabel)
  schemas/      # Pydantic request/response schemas
  routers/      # REST API endpoints + halaman web (Jinja2)
  services/     # helper (generate nomor RM/registrasi/invoice otomatis)
  templates/    # UI server-rendered (login, dashboard, pasien, pendaftaran,
                # antrian, rawat jalan/EMR, farmasi, billing)
  static/       # CSS + JS (vanilla, fetch-based SPA-lite)
alembic/        # migrasi database
scripts/seed.py # data awal (role, user demo, master data contoh)
tests/          # pytest: auth, RBAC, alur pasien end-to-end
```

**Stack:** FastAPI, SQLAlchemy 2.0, Alembic, PostgreSQL, Pydantic v2, JWT
(python-jose), bcrypt (passlib), Jinja2, pytest.

**Keamanan (Modul 32 - fondasi):** autentikasi JWT, password hashing bcrypt,
Role-Based Access Control per endpoint (`admin`, `dokter`, `perawat`,
`pendaftaran`, `farmasi`, `kasir`), CORS middleware.

## Menjalankan dengan Docker (disarankan)

```bash
docker compose up --build
```

Aplikasi akan berjalan di `http://localhost:8000`, otomatis menjalankan
migrasi Alembic dan seeding data awal saat container start.

## Menjalankan secara lokal

1. Pastikan PostgreSQL berjalan, lalu buat database & user:

   ```sql
   CREATE USER rme_user WITH PASSWORD 'rme_password';
   CREATE DATABASE rme_db OWNER rme_user;
   ```

2. Salin `.env.example` menjadi `.env` dan sesuaikan bila perlu.

3. Install dependencies:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

4. Jalankan migrasi database:

   ```bash
   alembic upgrade head
   ```

5. Seed data awal (role, user demo, master data contoh):

   ```bash
   python -m scripts.seed
   ```

6. Jalankan server:

   ```bash
   uvicorn app.main:app --reload
   ```

7. Buka `http://localhost:8000` untuk UI, atau `http://localhost:8000/docs`
   untuk dokumentasi API interaktif (Swagger).

## Akun Demo (dibuat oleh `scripts/seed.py`)

| Username | Password | Role |
|---|---|---|
| `admin` | `admin123` | admin |
| `dokter1` | `dokter123` | dokter |
| `perawat1` | `perawat123` | perawat |
| `pendaftaran1` | `daftar123` | pendaftaran |
| `farmasi1` | `farmasi123` | farmasi |
| `kasir1` | `kasir123` | kasir |

## Alur Pemakaian Dasar

1. Login sebagai `pendaftaran1` → buka **Pasien** → tambah pasien baru.
2. Buka **Pendaftaran** → daftarkan kunjungan (pilih poli & dokter) → dapat nomor antrian.
3. Login sebagai `dokter1` → dari halaman **Pendaftaran**, klik "Mulai Periksa" →
   masuk ke workspace **Rawat Jalan**: isi anamnesis, tanda vital, SOAP,
   diagnosis (cari ICD-10), lalu buat resep.
4. Login sebagai `farmasi1` → buka **Farmasi** → dispensing resep (stok otomatis berkurang).
5. Login sebagai `kasir1` → buka **Billing** → buat invoice & catat pembayaran.
6. Dashboard menampilkan ringkasan statistik real-time.

## Menjalankan Test

```bash
pytest -v
```

Test mencakup autentikasi, RBAC, dan alur end-to-end penuh:
pendaftaran pasien → kunjungan rawat jalan → SOAP → resep → dispensing
farmasi (potong stok) → invoice → pembayaran → dashboard.

## Roadmap Selanjutnya

- **Phase 2**: Rawat Inap (admission, visite, CPPT penuh), IGD (triage),
  Laboratorium (LIS), Radiologi (RIS/PACS), Inventory & Gudang, Purchasing.
- **Phase 3**: Integrasi BPJS (VClaim, SEP, INA-CBG), integrasi SATUSEHAT
  (FHIR), Asset Management, Akuntansi & Keuangan, Portal Pasien, Mobile App.
- **Phase 4**: AI Healthcare (AI SOAP generator, CDSS, prediksi risiko),
  Telemedicine, Business Intelligence, Predictive Analytics.

Model data (`app/models/`) sudah mengelompokkan domain secara terpisah
(master_data, encounter, pharmacy, billing, dsb.) sehingga modul-modul
lanjutan dapat ditambahkan sebagai package baru tanpa mengubah struktur inti.
