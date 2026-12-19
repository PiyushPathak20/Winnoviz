from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_list_inquiries():
    response = client.get("/api/inquiries")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_create_inquiry_live_ai():
    payload = {
        "name": "Test User",
        "email": "test@example.com",
        "phone": "9999999999",
        "message": "I was charged twice today and need an urgent refund.",
    }
    response = client.post("/api/inquiries", json=payload)
    assert response.status_code in (200, 201)
    data = response.json()
    print("\nAI Response:", data)
    assert data["category"] != "Needs Manual Review"