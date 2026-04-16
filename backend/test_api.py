from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_read_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_read_stats():
    response = client.get("/api/stats")
    assert response.status_code == 200
    assert "total_leads" in response.json()

def test_read_niches():
    response = client.get("/api/niches")
    assert response.status_code == 200
    assert "niches" in response.json()
