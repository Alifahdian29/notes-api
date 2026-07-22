# Notes API — Proyek UAS Cloud Computing

Aplikasi REST API sederhana untuk mencatat *notes* (CRUD), dibangun dalam
arsitektur **multi-container** menggunakan Docker & Docker Compose, disertai
pipeline **CI/CD** otomatis dengan GitHub Actions.

## 1. Arsitektur

```
Pengguna → [Container: api (Flask + Gunicorn)] → [Container: db (PostgreSQL)]
                     |                                    |
              persistent? (stateless)              persistent volume (db_data)
```

- **Service `api`**: aplikasi Flask (Python), dijalankan dengan Gunicorn, expose port `5000`.
- **Service `db`**: PostgreSQL 16, datanya disimpan di *named volume* `db_data` agar
  tetap ada walau container dihapus/dibuat ulang.
- Kedua service terhubung lewat *bridge network* `notes_network`, sehingga `api`
  bisa mengakses `db` cukup dengan hostname `db`.
- `api` baru akan start setelah `db` **healthy** (`depends_on.condition: service_healthy`),
  bukan cuma "sudah nyala", supaya tidak gagal konek saat startup.

## 2. Struktur Folder

```
notes-api/
├── app/
│   ├── __init__.py      # application factory
│   ├── config.py        # baca environment variable
│   ├── models.py        # model Note (SQLAlchemy)
│   └── routes.py        # endpoint REST API
├── tests/
│   └── test_api.py      # 7 automated test (pytest)
├── .github/workflows/
│   └── ci-cd.yml        # pipeline CI/CD GitHub Actions
├── Dockerfile
├── docker-compose.yml
├── .env.example
├── requirements.txt
├── pytest.ini
└── run.py
```

## 3. Menjalankan Secara Lokal

Prasyarat: Docker Desktop / Docker Engine + Docker Compose plugin.

```bash
# 1. Salin file environment
cp .env.example .env

# 2. Build & jalankan seluruh stack
docker compose up --build

# 3. Cek health
curl http://localhost:5000/health

# 4. Coba endpoint
curl -X POST http://localhost:5000/notes \
  -H "Content-Type: application/json" \
  -d '{"title":"Belajar Docker","content":"Multi-container itu seru"}'

curl http://localhost:5000/notes
```

Matikan stack (data tetap tersimpan di volume):
```bash
docker compose down
```

Matikan stack + hapus data (volume ikut terhapus):
```bash
docker compose down -v
```

## 4. Endpoint API

| Method | Endpoint          | Keterangan            |
|--------|-------------------|------------------------|
| GET    | `/health`          | Cek status app + db   |
| GET    | `/notes`           | List semua notes      |
| POST   | `/notes`           | Buat note baru         |
| GET    | `/notes/<id>`       | Detail satu note      |
| PUT    | `/notes/<id>`       | Update note            |
| DELETE | `/notes/<id>`       | Hapus note              |

## 5. Automated Testing

Test memakai `pytest` + SQLite in-memory (agar cepat & tidak butuh Postgres
aktif saat testing). Menguji: health check, validasi input, create, list,
get-not-found, update, delete.

```bash
pip install -r requirements.txt
pytest -v
```

## 6. Persistent Volume & Environment Variable

- Volume `db_data` di-mount ke `/var/lib/postgresql/data` pada container `db`
  → data PostgreSQL tetap ada meski container di-*restart* / dibangun ulang.
- Kredensial database **tidak** ditulis langsung di `docker-compose.yml`,
  melainkan dibaca dari file `.env` (lihat `.env.example`). File `.env` asli
  masuk `.gitignore` sehingga tidak pernah ikut ter-commit ke repository.

## 7. Health Check

- **db**: `pg_isready` — memastikan PostgreSQL siap menerima koneksi.
- **api**: `curl -f http://localhost:5000/health` — endpoint ini bahkan
  mengecek koneksi ke database, bukan cuma "proses hidup".

Simulasi ketahanan layanan (untuk laporan/video):
```bash
docker compose stop db
curl http://localhost:5000/health     # akan menunjukkan status database error
docker compose start db
curl http://localhost:5000/health     # kembali ok setelah db pulih
```

## 8. Pipeline CI/CD (GitHub Actions)

File: `.github/workflows/ci-cd.yml`, berjalan otomatis setiap `push`/`pull_request`
ke branch `main`. Dua job:

1. **test** — install dependency, jalankan seluruh automated test (`pytest`).
2. **build** — build Docker image, jalankan `docker compose up`, tunggu
   container `api` berstatus *healthy*, lalu `curl` endpoint `/health` sebagai
   smoke test. Jika gagal, log otomatis ditampilkan untuk debugging.

Job `build` hanya jalan kalau job `test` sukses (`needs: test`), sehingga
image yang gagal test tidak akan lanjut dibangun.

## 9. Rencana Pengembangan (jika dipindah ke cloud)

Jika aplikasi ini dipindahkan dari komputer lokal ke layanan cloud (VPS/Cloud
Run/dst), langkah lanjutannya:
- Push image ke Docker Hub / GitHub Container Registry lewat job tambahan di
  pipeline CI/CD (`docker push`), dengan tag berbasis commit SHA.
- Ganti `DATABASE_URL` agar menunjuk ke managed database (mis. Cloud SQL/RDS)
  atau tetap jalankan Postgres sebagai container terpisah di VPS.
- Tambahkan reverse proxy (Nginx/Traefik) di depan `api` untuk TLS & load
  balancing jika replika `api` lebih dari satu.
- Simpan secrets (password, token) di GitHub Secrets / secret manager cloud,
  bukan di file `.env` biasa.

## 10. Catatan

Data yang ditampilkan pada `/health` mencerminkan status *nyata* koneksi ke
database — bukan sekadar "container hidup" — sehingga cocok dipakai sebagai
bukti pemahaman konsep *health check* pada laporan UAS.
