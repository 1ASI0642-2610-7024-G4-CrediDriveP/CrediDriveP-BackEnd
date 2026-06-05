from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import Loan
from app.schemas.loan_schema import SimulationRequest, SimulationResponse, LoanListItem
from app.services import simulation_service

router = APIRouter(prefix="/loans", tags=["Loans"])


@router.post("/simulate", response_model=SimulationResponse)
def simulate(req: SimulationRequest, db: Session = Depends(get_db)):
    return simulation_service.simulate(req, db, persist=False)


@router.post("", response_model=SimulationResponse, status_code=201)
def create_loan(req: SimulationRequest, db: Session = Depends(get_db)):
    return simulation_service.simulate(req, db, persist=True)


@router.get("", response_model=List[LoanListItem])
def list_loans(client_id: int | None = None, db: Session = Depends(get_db)):
    q = db.query(Loan)
    if client_id:
        q = q.filter(Loan.client_id == client_id)
    return q.order_by(Loan.created_at.desc()).all()


@router.get("/{loan_id}", response_model=LoanListItem)
def get_loan(loan_id: int, db: Session = Depends(get_db)):
    loan = db.query(Loan).get(loan_id)
    if not loan:
        raise HTTPException(404, "Crédito no encontrado")
    return loan


@router.delete("/{loan_id}", status_code=204)
def delete_loan(loan_id: int, db: Session = Depends(get_db)):
    loan = db.query(Loan).get(loan_id)
    if not loan:
        raise HTTPException(404, "Crédito no encontrado")
    db.delete(loan)
    db.commit()
