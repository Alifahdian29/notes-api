import pytest

from app import create_app
from app.config import TestConfig
from app.models import db


@pytest.fixture
def client():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.session.remove()
        db.drop_all()


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_create_note_success(client):
    response = client.post(
        "/notes", json={"title": "Belajar Docker", "content": "Multi-container"}
    )
    assert response.status_code == 201
    data = response.get_json()
    assert data["title"] == "Belajar Docker"
    assert data["id"] is not None


def test_create_note_without_title_fails(client):
    response = client.post("/notes", json={"content": "Tanpa judul"})
    assert response.status_code == 400


def test_list_notes(client):
    client.post("/notes", json={"title": "Catatan 1", "content": "Isi 1"})
    client.post("/notes", json={"title": "Catatan 2", "content": "Isi 2"})

    response = client.get("/notes")
    assert response.status_code == 200
    assert len(response.get_json()) == 2


def test_get_note_not_found(client):
    response = client.get("/notes/999")
    assert response.status_code == 404


def test_update_note(client):
    created = client.post("/notes", json={"title": "Awal", "content": "Isi awal"})
    note_id = created.get_json()["id"]

    response = client.put(f"/notes/{note_id}", json={"title": "Sudah diubah"})
    assert response.status_code == 200
    assert response.get_json()["title"] == "Sudah diubah"


def test_delete_note(client):
    created = client.post("/notes", json={"title": "Hapus aku", "content": ""})
    note_id = created.get_json()["id"]

    response = client.delete(f"/notes/{note_id}")
    assert response.status_code == 200

    follow_up = client.get(f"/notes/{note_id}")
    assert follow_up.status_code == 404
