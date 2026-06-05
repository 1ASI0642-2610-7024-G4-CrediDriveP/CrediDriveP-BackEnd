from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel, condecimal
from typing import Optional

from app.database import get_db
from app.models import Insurance, Commission, InsuranceType, InsuranceBase, CommissionPeriodicity

router = APIRouter(prefix="/catalog", tags=["Catalog"])


class InsuranceIn(BaseModel):
    name: str
    type: InsuranceType
    rate: condecimal(ge=0, max_digits=8, decimal_places=6)
    base: InsuranceBase
    is_mandatory: bool = True


class InsuranceOut(InsuranceIn):
    id: int
    is_active: bool

    class Config:
        from_attributes = True


class CommissionIn(BaseModel):
    concept: str
    amount: condecimal(ge=0, max_digits=12, decimal_places=2)
    periodicity: CommissionPeriodicity


class CommissionOut(CommissionIn):
    id: int
    is_active: bool

    class Config:
        from_attributes = True


@router.get("/insurances", response_model=List[InsuranceOut])
def list_insurances(db: Session = Depends(get_db)):
    return db.query(Insurance).filter(Insurance.is_active == True).all()


@router.post("/insurances", response_model=InsuranceOut, status_code=201)
def create_insurance(payload: InsuranceIn, db: Session = Depends(get_db)):
    ins = Insurance(**payload.model_dump())
    db.add(ins); db.commit(); db.refresh(ins)
    return ins


@router.get("/commissions", response_model=List[CommissionOut])
def list_commissions(db: Session = Depends(get_db)):
    return db.query(Commission).filter(Commission.is_active == True).all()


@router.post("/commissions", response_model=CommissionOut, status_code=201)
def create_commission(payload: CommissionIn, db: Session = Depends(get_db)):
    c = Commission(**payload.model_dump())
    db.add(c); db.commit(); db.refresh(c)
    return c
