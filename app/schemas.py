"""
Pydantic schemas for request/response validation and serialization.
Separating schemas from models keeps the API contract clean and independent of DB internals.
"""

from pydantic import BaseModel, ConfigDict


# ── Bank schemas ──────────────────────────────────────────────────────────────

class BankBase(BaseModel):
    name: str


class BankResponse(BankBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


# ── Branch schemas ────────────────────────────────────────────────────────────

class BranchBase(BaseModel):
    ifsc: str
    branch: str
    address: str | None = None
    city: str | None = None
    district: str | None = None
    state: str | None = None


class BranchResponse(BranchBase):
    """Flat branch response — bank details embedded for convenience."""
    bank: BankResponse

    model_config = ConfigDict(from_attributes=True)


# ── Pagination wrapper ────────────────────────────────────────────────────────

class PaginatedBanks(BaseModel):
    total: int
    skip: int
    limit: int
    data: list[BankResponse]


class PaginatedBranches(BaseModel):
    total: int
    skip: int
    limit: int
    data: list[BranchResponse]
