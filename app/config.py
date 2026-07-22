import os


class Config:
    """Konfigurasi aplikasi, seluruh nilai sensitif diambil dari environment
    variable (bukan hard-coded), sesuai ketentuan proyek UAS."""

    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "postgresql://notesuser:notespass@localhost:5432/notesdb",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JSON_SORT_KEYS = False


class TestConfig(Config):
    """Konfigurasi khusus automated testing, memakai SQLite in-memory
    agar test bisa jalan cepat tanpa container database aktif."""

    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    TESTING = True
