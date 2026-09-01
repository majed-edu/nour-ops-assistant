from fastapi.testclient import (
    TestClient,
)

from api import app
from config import (
    ADMIN_API_KEY,
    READONLY_API_KEY,
)


client = TestClient(app)


def test_health():

    response = client.get(
        "/health"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "ok"


def test_chat_without_api_key():

    response = client.post(
        "/chat",
        json={
            "message":
                "كم مخزون iPad؟"
        },
    )

    assert response.status_code == 401


def test_chat_invalid_api_key():

    response = client.post(
        "/chat",
        headers={
            "X-API-Key":
                "invalid-key"
        },
        json={
            "message":
                "كم مخزون iPad؟"
        },
    )

    assert response.status_code == 403


def test_chat_empty_message():

    response = client.post(
        "/chat",
        headers={
            "X-API-Key":
                READONLY_API_KEY
        },
        json={
            "message":
                ""
        },
    )

    assert response.status_code == 400