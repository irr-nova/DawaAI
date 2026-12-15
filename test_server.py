import io, pytest
from fastapi.testclient import TestClient
import server
c = TestClient(server.app)
PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 20
up = lambda b, n="a.png": {"file": (n, io.BytesIO(b), "image/png")}

def test_success(monkeypatch):
    monkeypatch.setattr(server, "call_gemini", lambda d, m: {"ocr_text": "x", "medicines": []})
    assert c.post("/api/ocr", files=up(PNG)).json()["ocr_text"] == "x"
def test_invalid_file():
    assert c.post("/api/ocr", files=up(b"%PDF-1.4 hi", "a.pdf")).status_code == 415
def test_empty_file():
    assert c.post("/api/ocr", files=up(b"")).status_code == 400
def test_too_large():
    assert c.post("/api/ocr", files=up(PNG + b"0" * 8_000_000)).status_code == 413
def test_missing_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    assert c.post("/api/ocr", files=up(PNG)).status_code == 500
def test_gemini_failure(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    class R: status_code = 503
    monkeypatch.setattr(server.httpx, "post", lambda *a, **k: R())
    r = c.post("/api/ocr", files=up(PNG)); assert r.status_code == 502 and "503" in r.json()["detail"]
