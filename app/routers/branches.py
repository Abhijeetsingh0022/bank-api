"""
Branches router.
Endpoints:
  GET /branches            → paginated list with optional state/city filter
  GET /branches/{ifsc}     → single branch by IFSC code
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import Branch
from app.schemas import BranchResponse, PaginatedBranches

router = APIRouter(prefix="/branches", tags=["Branches"])


@router.get("", response_model=PaginatedBranches, summary="List branches with optional filters")
def list_branches(
    state: str | None = Query(None, description="Filter by state"),
    city: str | None = Query(None, description="Filter by city"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """
    Return a paginated list of branches.
    Optionally filter by `state` and/or `city`.
    Bank details are eagerly loaded to avoid N+1 queries.
    """
    query = db.query(Branch).options(joinedload(Branch.bank))

    if state:
        query = query.filter(Branch.state.ilike(f"%{state}%"))
    if city:
        query = query.filter(Branch.city.ilike(f"%{city}%"))

    total = query.count()
    branches = query.offset(skip).limit(limit).all()
    return {"total": total, "skip": skip, "limit": limit, "data": branches}


@router.get("/{ifsc}", response_model=BranchResponse, summary="Get branch by IFSC code")
def get_branch(ifsc: str, db: Session = Depends(get_db)):
    """
    Fetch a single branch by its unique IFSC code.
    IFSC is India's bank routing code (e.g. SBIN0000001).
    """
    branch = (
        db.query(Branch)
        .options(joinedload(Branch.bank))
        .filter(Branch.ifsc == ifsc.upper())
        .first()
    )
    if not branch:
        raise HTTPException(status_code=404, detail=f"Branch with IFSC={ifsc} not found.")
    return branch
