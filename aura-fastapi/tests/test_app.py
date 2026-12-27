import os
import tempfile

os.environ["AURA_DB"] = os.path.join(tempfile.mkdtemp(), "test.db")
os.environ["ADMIN_PASSWORD"] = "test-pass"

from fastapi.testclient import TestClient

from app.main import app

JPEG = b"\xff\xd8\xff" + b"0" * 10


def test_save_view_delete():
    with TestClient(app) as c:
        auth = ("admin", "test-pass")
        assert c.get("/").status_code == 200
        ok = c.post("/api/save", files={"photo": ("a.jpg", JPEG)}, data={"aura": "Glow", "points": 5})
        assert ok.status_code == 201
        bad = c.post("/api/save", files={"photo": ("a.jpg", b"text")}, data={"aura": "Glow", "points": 5})
        assert bad.status_code == 400
        assert c.get("/admin").status_code == 401
        assert "Glow" in c.get("/admin", auth=auth).text
        assert c.get("/admin/photo/1", auth=auth).content == JPEG
        c.post("/admin/delete/1", auth=auth)
        assert c.get("/admin/photo/1", auth=auth).status_code == 404
