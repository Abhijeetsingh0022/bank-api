"""
Test suite for the Bank Branch API.
Uses FastAPI's TestClient (backed by httpx) — no running server needed.
A fresh in-memory SQLite DB is used for each test session.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db
from app.models import Bank, Branch

# ── In-memory test DB setup ───────────────────────────────────────────────────
# StaticPool ensures every SQLAlchemy connection (setup, sessions, queries)
# shares the SAME underlying sqlite connection — required for in-memory SQLite,
# otherwise each connection gets an isolated empty database.
TEST_DATABASE_URL = "sqlite://"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="session", autouse=True)
def setup_database():
    """Create tables and seed test data once for the entire test session."""
    Base.metadata.create_all(bind=test_engine)

    db = TestingSession()
    bank = Bank(id=1, name="State Bank of India")
    branch = Branch(
        ifsc="SBIN0000001",
        bank_id=1,
        branch="Main Branch",
        address="Mumbai HQ",
        city="Mumbai",
        district="Mumbai",
        state="Maharashtra",
    )
    db.add_all([bank, branch])
    db.commit()
    db.close()

    yield

    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(scope="module")
def client():
    return TestClient(app)


# ── Health check ──────────────────────────────────────────────────────────────

def test_health_check(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"

def test_root_endpoint(client):
    resp = client.get("/")
    assert resp.status_code == 200
    body = resp.json()
    assert body["message"] == "Bank Branch API is running"



# ── Banks endpoints ───────────────────────────────────────────────────────────

def test_list_banks_returns_200(client):
    resp = client.get("/banks")
    assert resp.status_code == 200
    body = resp.json()
    assert "data" in body
    assert body["total"] >= 1


def test_list_banks_pagination(client):
    resp = client.get("/banks?skip=0&limit=1")
    assert resp.status_code == 200
    assert len(resp.json()["data"]) <= 1


def test_get_bank_by_id(client):
    resp = client.get("/banks/1")
    assert resp.status_code == 200
    assert resp.json()["name"] == "State Bank of India"


def test_get_bank_not_found(client):
    resp = client.get("/banks/9999")
    assert resp.status_code == 404


def test_search_banks(client):
    resp = client.get("/banks/search?q=State")
    assert resp.status_code == 200
    assert resp.json()["total"] >= 1


def test_get_bank_branches(client):
    resp = client.get("/banks/1/branches")
    assert resp.status_code == 200
    branches = resp.json()
    assert isinstance(branches, list)
    assert branches[0]["ifsc"] == "SBIN0000001"


# ── Branches endpoints ────────────────────────────────────────────────────────

def test_list_branches_returns_200(client):
    resp = client.get("/branches")
    assert resp.status_code == 200
    assert resp.json()["total"] >= 1


def test_get_branch_by_ifsc(client):
    resp = client.get("/branches/SBIN0000001")
    assert resp.status_code == 200
    body = resp.json()
    assert body["ifsc"] == "SBIN0000001"
    assert body["bank"]["name"] == "State Bank of India"


def test_get_branch_ifsc_case_insensitive(client):
    resp = client.get("/branches/sbin0000001")
    assert resp.status_code == 200


def test_get_branch_not_found(client):
    resp = client.get("/branches/XXXX9999999")
    assert resp.status_code == 404


def test_filter_branches_by_state(client):
    resp = client.get("/branches?state=Maharashtra")
    assert resp.status_code == 200
    assert resp.json()["total"] >= 1


def test_filter_branches_by_city(client):
    resp = client.get("/branches?city=Mumbai")
    assert resp.status_code == 200
    assert resp.json()["total"] >= 1
