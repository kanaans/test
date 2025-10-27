from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def _auth_headers() -> dict[str, str]:
    return {"Authorization": "Bearer test-token"}


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_llm_generate_stub() -> None:
    response = client.post(
        "/llm/generate",
        json={"prompt": "Hello", "max_new_tokens": 16},
        headers=_auth_headers(),
    )
    assert response.status_code == 200
    assert "Stub response" in response.json()["output"]


def test_history_empty() -> None:
    response = client.get("/history/", headers=_auth_headers())
    assert response.status_code == 200
    assert response.json()["entries"] == []

def test_requires_auth() -> None:
    response = client.post(
        "/llm/generate",
        json={"prompt": "No auth", "max_new_tokens": 8},
    )
    assert response.status_code == 401
