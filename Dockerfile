# Base image resmi, versi slim (dikunci ke Debian bookworm yang stabil,
# menghindari isu mirror repo pada versi Debian "trixie" yang lebih baru)
FROM python:3.11-slim-bookworm

# Working directory di dalam container
WORKDIR /app

# Install dependency sistem minimal yang dibutuhkan psycopg2 & healthcheck
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl gcc libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Install dependency python dulu (memanfaatkan Docker layer cache)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Salin source code aplikasi
COPY . .

# Jalankan sebagai user non-root demi keamanan
RUN useradd -m appuser
USER appuser

EXPOSE 5000

# Perintah menjalankan aplikasi dengan gunicorn (production-ready)
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--preload", "run:app"]
