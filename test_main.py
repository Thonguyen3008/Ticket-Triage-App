import pytest
from fastapi.testclient import TestClient

import main
from main import Classification


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "DB_PATH", str(tmp_path / "test.db"))
    main.init_db()
    return TestClient(main.app)


def fake(category="billing", urgency="high"):
    return lambda text: Classification(category=category, urgency=urgency, summary="Tóm tắt thử")


def test_create_and_list(client, monkeypatch):
    monkeypatch.setattr(main, "classify", fake())
    r = client.post("/tickets", json={"text": "Bị trừ tiền 2 lần"})
    assert r.status_code == 201
    assert r.json()["category"] == "billing"
    assert len(client.get("/tickets").json()) == 1


def test_filter_by_urgency(client, monkeypatch):
    monkeypatch.setattr(main, "classify", fake(urgency="high"))
    client.post("/tickets", json={"text": "Khẩn cấp"})
    monkeypatch.setattr(main, "classify", fake(category="other", urgency="low"))
    client.post("/tickets", json={"text": "Cảm ơn"})
    assert len(client.get("/tickets", params={"urgency": "high"}).json()) == 1
    assert len(client.get("/tickets", params={"category": "other"}).json()) == 1


def test_invalid_filter_rejected(client):
    assert client.get("/tickets", params={"urgency": "super"}).status_code == 422


def test_empty_text_rejected(client):
    assert client.post("/tickets", json={"text": ""}).status_code == 422


def test_classifier_failure_returns_502_and_saves_nothing(client, monkeypatch):
    def boom(text):
        raise RuntimeError("API down")

    monkeypatch.setattr(main, "classify", boom)
    assert client.post("/tickets", json={"text": "xin chào"}).status_code == 502
    assert client.get("/tickets").json() == []


def test_stats(client, monkeypatch):
    monkeypatch.setattr(main, "classify", fake())
    client.post("/tickets", json={"text": "a b c"})
    client.post("/tickets", json={"text": "d e f"})
    assert client.get("/stats").json()["by_category"] == {"billing": 2}

def test_delete_ticket(client, monkeypatch):
    monkeypatch.setattr(main, "classify", fake())
    created = client.post("/tickets", json={"text": "Lỗi không thể xóa được"}).json()
    ticket_id = created["id"]

    res = client.delete(f"/tickets/{ticket_id}")
    assert res.status_code == 200
    assert res.json() =={"Deleted": True, "id": ticket_id}

    tickets = client.get("/tickets").json()
    assert all(t["id"] != ticket_id for t in tickets)
    assert client.get("/stats").json()["by_category"] == {}


def test_delete_nonexistent_ticket_returns_404(client):
    res = client.delete("/tickets/999999")
    assert res.status_code == 404
    assert res.json()["detail"] == "Không tìm thấy ticket #999999"

