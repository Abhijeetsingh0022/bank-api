"""
Banks router.
Endpoints:
  GET /banks          → paginated list of all banks
  GET /banks/{id}     → single bank with its branches
  GET /banks/search   → search banks by name
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Bank
from app.schemas import BankResponse, PaginatedBanks, BranchResponse

router = APIRouter(prefix="/banks", tags=["Banks"])


@router.get("", response_model=PaginatedBanks, summary="List all banks")
def list_banks(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(20, ge=1, le=100, description="Max records to return"),
    db: Session = Depends(get_db),
):
    """Return a paginated list of banks."""
    total = db.query(Bank).count()
    banks = db.query(Bank).offset(skip).limit(limit).all()
    return {"total": total, "skip": skip, "limit": limit, "data": banks}


@router.get("/search", response_model=PaginatedBanks, summary="Search banks by name")
def search_banks(
    q: str = Query(..., min_length=2, description="Partial bank name to search"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Case-insensitive partial-match search on bank names."""
    query = db.query(Bank).filter(Bank.name.ilike(f"%{q}%"))
    total = query.count()
    banks = query.offset(skip).limit(limit).all()
    return {"total": total, "skip": skip, "limit": limit, "data": banks}


@router.get("/{bank_id}", response_model=BankResponse, summary="Get bank by ID")
def get_bank(bank_id: int, db: Session = Depends(get_db)):
    """Fetch a single bank by its numeric ID."""
    bank = db.query(Bank).filter(Bank.id == bank_id).first()
    if not bank:
        raise HTTPException(status_code=404, detail=f"Bank with id={bank_id} not found.")
    return bank


@router.get("/{bank_id}/branches", response_model=list[BranchResponse], summary="Get all branches of a bank")
def get_bank_branches(bank_id: int, db: Session = Depends(get_db)):
    """Return all branches belonging to a specific bank."""
    bank = db.query(Bank).filter(Bank.id == bank_id).first()
    if not bank:
        raise HTTPException(status_code=404, detail=f"Bank with id={bank_id} not found.")
    return bank.branches
