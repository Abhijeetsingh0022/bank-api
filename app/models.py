"""
SQLAlchemy ORM models.
Each class maps to a database table — mirrors the assignment's dataset schema.
"""

from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class Bank(Base):
    __tablename__ = "bank"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True, index=True)

    # One bank → many branches
    branches = relationship("Branch", back_populates="bank", lazy="select")

    def __repr__(self) -> str:
        return f"<Bank id={self.id} name={self.name!r}>"


class Branch(Base):
    __tablename__ = "branch"

    ifsc = Column(String(20), primary_key=True, index=True)
    bank_id = Column(Integer, ForeignKey("bank.id"), nullable=False)
    branch = Column(String(100), nullable=False)
    address = Column(String(250))
    city = Column(String(50))
    district = Column(String(50))
    state = Column(String(50))

    # Many branches → one bank
    bank = relationship("Bank", back_populates="branches")

    def __repr__(self) -> str:
        return f"<Branch ifsc={self.ifsc!r} branch={self.branch!r}>"
