from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

def test_queue():
    rows = client.get("/api/queue").json()
    assert len(rows) == 3
    assert rows[0]["priority"] > rows[-1]["priority"]

def test_missing():
    assert client.get("/api/records/unknown").status_code == 404

def test_review():
    row = client.get("/api/queue").json()[0]
    action = client.post(f"/api/records/{row['id']}/actions").json()
    assert action["status"] == "pending_approval"
    url = f"/api/actions/{action['id']}/decision"
    response = client.post(url,json={"decision":"approved","reviewer":"Demo lead"})
    assert response.json()["status"] == "approved"
    assert response.json()["executed"] is False
    assert client.post(url,json={"decision":"rejected","reviewer":"Demo lead"}).status_code == 409
