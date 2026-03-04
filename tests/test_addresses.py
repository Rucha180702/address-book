"""
Integration tests for the Address Book API.
Uses an in-memory SQLite database so tests are fully isolated and leave no files behind.
"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app

# ---------------------------------------------------------------------------
# Test database setup — in-memory SQLite with StaticPool so all connections
# share the same underlying DB connection (required for :memory: databases).
# ---------------------------------------------------------------------------

TEST_DATABASE_URL = "sqlite:///:memory:"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


def override_get_db():
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(autouse=True)
def setup_database():
    """Create tables before each test and drop them after."""
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture()
def client():
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

SAMPLE_ADDRESS = {
    "name": "Eastvantage HQ",
    "street": "3rd Avenue cor. 31st Street",
    "city": "Taguig",
    "state": "Metro Manila",
    "country": "Philippines",
    "postal_code": "1634",
    "latitude": 14.5547,
    "longitude": 121.0244,
}


def create_sample(client: TestClient, overrides: dict | None = None) -> dict:
    payload = {**SAMPLE_ADDRESS, **(overrides or {})}
    resp = client.post("/api/v1/addresses/", json=payload)
    assert resp.status_code == 201
    return resp.json()


# ---------------------------------------------------------------------------
# CREATE
# ---------------------------------------------------------------------------


def test_create_address(client: TestClient):
    data = create_sample(client)
    assert data["id"] == 1
    assert data["city"] == "Taguig"
    assert data["latitude"] == 14.5547


def test_create_address_missing_required_field(client: TestClient):
    payload = {**SAMPLE_ADDRESS}
    del payload["street"]
    resp = client.post("/api/v1/addresses/", json=payload)
    assert resp.status_code == 422


def test_create_address_invalid_latitude(client: TestClient):
    resp = client.post("/api/v1/addresses/", json={**SAMPLE_ADDRESS, "latitude": 999})
    assert resp.status_code == 422


def test_create_address_invalid_longitude(client: TestClient):
    resp = client.post("/api/v1/addresses/", json={**SAMPLE_ADDRESS, "longitude": -999})
    assert resp.status_code == 422


# ---------------------------------------------------------------------------
# READ
# ---------------------------------------------------------------------------


def test_get_address(client: TestClient):
    created = create_sample(client)
    resp = client.get(f"/api/v1/addresses/{created['id']}")
    assert resp.status_code == 200
    assert resp.json()["id"] == created["id"]


def test_get_address_not_found(client: TestClient):
    resp = client.get("/api/v1/addresses/9999")
    assert resp.status_code == 404


def test_list_addresses(client: TestClient):
    create_sample(client)
    create_sample(client, {"name": "Second"})
    resp = client.get("/api/v1/addresses/")
    assert resp.status_code == 200
    assert len(resp.json()) == 2


def test_list_addresses_pagination(client: TestClient):
    for i in range(5):
        create_sample(client, {"name": f"Addr {i}"})
    resp = client.get("/api/v1/addresses/?skip=2&limit=2")
    assert resp.status_code == 200
    assert len(resp.json()) == 2


# ---------------------------------------------------------------------------
# UPDATE
# ---------------------------------------------------------------------------


def test_update_address(client: TestClient):
    created = create_sample(client)
    resp = client.put(
        f"/api/v1/addresses/{created['id']}",
        json={"city": "Makati", "postal_code": "1200"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["city"] == "Makati"
    assert data["postal_code"] == "1200"
    # unchanged fields must remain intact
    assert data["street"] == SAMPLE_ADDRESS["street"]


def test_update_address_not_found(client: TestClient):
    resp = client.put("/api/v1/addresses/9999", json={"city": "Ghost"})
    assert resp.status_code == 404


def test_update_address_invalid_latitude(client: TestClient):
    created = create_sample(client)
    resp = client.put(f"/api/v1/addresses/{created['id']}", json={"latitude": 200})
    assert resp.status_code == 422


# ---------------------------------------------------------------------------
# DELETE
# ---------------------------------------------------------------------------


def test_delete_address(client: TestClient):
    created = create_sample(client)
    resp = client.delete(f"/api/v1/addresses/{created['id']}")
    assert resp.status_code == 204
    # verify it's gone
    assert client.get(f"/api/v1/addresses/{created['id']}").status_code == 404


def test_delete_address_not_found(client: TestClient):
    resp = client.delete("/api/v1/addresses/9999")
    assert resp.status_code == 404


# ---------------------------------------------------------------------------
# NEARBY SEARCH
# ---------------------------------------------------------------------------


def test_nearby_finds_close_address(client: TestClient):
    # BGC, Taguig — very close to sample coords
    create_sample(client)
    resp = client.get("/api/v1/addresses/nearby?latitude=14.5547&longitude=121.0244&distance_km=1")
    assert resp.status_code == 200
    assert len(resp.json()) == 1


def test_nearby_excludes_far_address(client: TestClient):
    # Sample address is in Manila (~14.55, 121.02)
    # Search origin is in London (~51.5, -0.12) with a 10 km radius — should return nothing
    create_sample(client)
    resp = client.get("/api/v1/addresses/nearby?latitude=51.5074&longitude=-0.1278&distance_km=10")
    assert resp.status_code == 200
    assert len(resp.json()) == 0


def test_nearby_multiple_addresses(client: TestClient):
    # Close address: BGC area
    create_sample(client, {"latitude": 14.5547, "longitude": 121.0244})
    # Far address: Sydney
    create_sample(client, {"latitude": -33.8688, "longitude": 151.2093, "name": "Sydney"})
    resp = client.get("/api/v1/addresses/nearby?latitude=14.5547&longitude=121.0244&distance_km=5")
    assert resp.status_code == 200
    assert len(resp.json()) == 1  # only the BGC one


def test_nearby_invalid_params(client: TestClient):
    resp = client.get("/api/v1/addresses/nearby?latitude=999&longitude=0&distance_km=10")
    assert resp.status_code == 422

    resp = client.get("/api/v1/addresses/nearby?latitude=14.5&longitude=0&distance_km=-1")
    assert resp.status_code == 422
