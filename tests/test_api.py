"""Unit test - Member 3: HTTP interface."""
import datetime as dt

from fastapi.testclient import TestClient

TODAY = dt.date(2026, 12, 1)


def test_api_chat_roundtrip(tmp_path, monkeypatch):
    from app.dialogue.manager import DialogueManager
    from app.interfaces import api
    monkeypatch.setattr(api, "_manager", DialogueManager(db_path=str(tmp_path / "api.db"), clock=lambda: TODAY))
    client = TestClient(api.app)
    assert client.get("/health").json()["status"] == "ok"
    r = client.post("/chat", json={"session_id": "api-1", "message": "REF-2026-0002 at Hilltop tomorrow"})
    body = r.json()
    assert r.status_code == 200 and body["stage"] == "offering" and body["slots"]["specialty"] == "dermatology"
    assert client.get("/session/api-1").json()["turn"] == 1
    assert client.post("/chat", json={"session_id": "bad id!", "message": "hi"}).status_code == 422
    assert client.post("/chat", json={"session_id": "api-1"}).status_code == 422       # missing field
    assert client.get("/session/nope").status_code == 404
