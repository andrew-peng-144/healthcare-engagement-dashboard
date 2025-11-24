from fastapi.testclient import TestClient
from backend.main import app
import pytest

client = TestClient(app)

def test_list_physicians():
    response = client.get("/physicians")
    assert response.status_code == 200
    body = response.json()
    print(body)
    assert "physicians" in body

def test_list_physicians_with_query():
    response = client.get("/physicians?state=GA&specialty=Neurology")
    assert response.status_code == 200
    body = response.json()
    print(body)
    assert "physicians" in body
    assert body["physicians"][0]["state"] == "GA"
    assert body["physicians"][0]["specialty"] == "Neurology"
