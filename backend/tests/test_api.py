from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    assert client.get("/api/health").json() == {"status": "ok"}


def test_export_requires_review_confirmation():
    response = client.post("/api/prescriptions/export/txt", json={"prescription": {}, "reviewed": False})
    assert response.status_code == 400


def test_extract_rejects_non_image_content_type():
    response = client.post("/api/prescriptions/extract", files={"file": ("notes.txt", b"hello", "text/plain")})
    assert response.status_code == 415

