"""
Seed script — populates the database with sample Bank + Branch data.
Run once after setting up the project:
    python seed.py

In production, replace this with your actual dataset import (CSV / SQL dump).
"""

from app.database import SessionLocal, engine, Base
from app.models import Bank, Branch

# ── Create tables if they don't exist ────────────────────────────────────────
Base.metadata.create_all(bind=engine)


BANKS = [
    {"id": 1, "name": "State Bank of India"},
    {"id": 2, "name": "HDFC Bank"},
    {"id": 3, "name": "ICICI Bank"},
]

BRANCHES = [
    {
        "ifsc": "SBIN0000001",
        "bank_id": 1,
        "branch": "Main Branch",
        "address": "State Bank Bhavan, Madame Cama Road",
        "city": "Mumbai",
        "district": "Mumbai",
        "state": "Maharashtra",
    },
    {
        "ifsc": "SBIN0000002",
        "bank_id": 1,
        "branch": "New Delhi Main",
        "address": "11 Sansad Marg",
        "city": "New Delhi",
        "district": "New Delhi",
        "state": "Delhi",
    },
    {
        "ifsc": "HDFC0000001",
        "bank_id": 2,
        "branch": "Connaught Place",
        "address": "Block A, Connaught Place",
        "city": "New Delhi",
        "district": "New Delhi",
        "state": "Delhi",
    },
    {
        "ifsc": "ICIC0000001",
        "bank_id": 3,
        "branch": "Bandra Kurla Complex",
        "address": "ICICI Bank Tower, BKC",
        "city": "Mumbai",
        "district": "Mumbai",
        "state": "Maharashtra",
    },
]


def seed():
    db = SessionLocal()
    try:
        # Skip if data already exists
        if db.query(Bank).count() > 0:
            print("Database already seeded. Skipping.")
            return

        db.bulk_insert_mappings(Bank, BANKS)
        db.bulk_insert_mappings(Branch, BRANCHES)
        db.commit()
        print(f"✅  Seeded {len(BANKS)} banks and {len(BRANCHES)} branches.")
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()


if __name__ == "__main__":
    seed()
