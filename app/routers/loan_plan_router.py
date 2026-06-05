from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import LoanPlan, Insurance, Commission, LoanPlanInsurance, LoanPlanCommission
from app.schemas.loan_plan_schema import LoanPlanCreate, LoanPlanResponse

router = APIRouter(prefix="/loan-plans", tags=["LoanPlans"])


@router.get("", response_model=List[LoanPlanResponse])
def list_plans(db: Session = Depends(get_db)):
    return db.query(LoanPlan).filter(LoanPlan.is_active == True).all()


@router.post("", response_model=LoanPlanResponse, status_code=201)
def create_plan(payload: LoanPlanCreate, db: Session = Depends(get_db)):
    data = payload.model_dump(exclude={"insurance_ids", "commission_ids"})
    plan = LoanPlan(**data)
    db.add(plan)
    db.flush()
    for ins_id in payload.insurance_ids:
        if not db.query(Insurance).get(ins_id):
            raise HTTPException(400, f"Seguro {ins_id} no existe")
        db.add(LoanPlanInsurance(plan_id=plan.id, insurance_id=ins_id))
    for com_id in payload.commission_ids:
        if not db.query(Commission).get(com_id):
            raise HTTPException(400, f"Comisión {com_id} no existe")
        db.add(LoanPlanCommission(plan_id=plan.id, commission_id=com_id))
    db.commit()
    db.refresh(plan)
    return plan


@router.get("/{plan_id}", response_model=LoanPlanResponse)
def get_plan(plan_id: int, db: Session = Depends(get_db)):
    plan = db.query(LoanPlan).get(plan_id)
    if not plan:
        raise HTTPException(404, "Plan no encontrado")
    return plan
