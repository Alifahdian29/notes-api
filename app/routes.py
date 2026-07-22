from flask import Blueprint, jsonify, render_template, request
from sqlalchemy import text

from .models import Note, db

api = Blueprint("api", __name__)


@api.get("/")
def index():
    """Halaman web sederhana untuk demo visual (form tambah/lihat/hapus catatan)."""
    return render_template("index.html")


@api.get("/health")
def health():
    """Endpoint health check: dipakai Docker healthcheck & load balancer
    untuk memastikan aplikasi + koneksi database benar-benar hidup."""
    try:
        db.session.execute(text("SELECT 1"))
        db_status = "ok"
    except Exception as exc:  # noqa: BLE001
        db_status = f"error: {exc}"

    status_code = 200 if db_status == "ok" else 503
    return jsonify({"status": "ok", "database": db_status}), status_code


@api.get("/notes")
def list_notes():
    notes = Note.query.order_by(Note.id.desc()).all()
    return jsonify([n.to_dict() for n in notes]), 200


@api.get("/notes/<int:note_id>")
def get_note(note_id):
    note = Note.query.get(note_id)
    if note is None:
        return jsonify({"error": "Note not found"}), 404
    return jsonify(note.to_dict()), 200


@api.post("/notes")
def create_note():
    data = request.get_json(silent=True) or {}
    title = data.get("title", "").strip()
    content = data.get("content", "").strip()

    if not title:
        return jsonify({"error": "Field 'title' wajib diisi"}), 400

    note = Note(title=title, content=content)
    db.session.add(note)
    db.session.commit()
    return jsonify(note.to_dict()), 201


@api.put("/notes/<int:note_id>")
def update_note(note_id):
    note = Note.query.get(note_id)
    if note is None:
        return jsonify({"error": "Note not found"}), 404

    data = request.get_json(silent=True) or {}
    if "title" in data:
        title = data["title"].strip()
        if not title:
            return jsonify({"error": "Field 'title' tidak boleh kosong"}), 400
        note.title = title
    if "content" in data:
        note.content = data["content"]

    db.session.commit()
    return jsonify(note.to_dict()), 200


@api.delete("/notes/<int:note_id>")
def delete_note(note_id):
    note = Note.query.get(note_id)
    if note is None:
        return jsonify({"error": "Note not found"}), 404

    db.session.delete(note)
    db.session.commit()
    return jsonify({"message": "Note deleted"}), 200
