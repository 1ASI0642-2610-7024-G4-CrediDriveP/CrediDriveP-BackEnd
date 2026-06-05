from pydantic import BaseModel, Field, condecimal
from typing import List, Optional
from datetime import date, datetime
from app.models.enums import Currency, LoanStatus, GraceType


class SimulationRequest(BaseModel):
    name: str = Field(..., max_length=120)
    vehicle_id: int
    plan_id: int
    client_id: Optional[int] = None
    down_payment: condecimal(ge=0, max_digits=12, decimal_places=2)
    start_date: date
    exchange_rate: Optional[condecimal(gt=0, max_digits=10, decimal_places=4)] = None


class ScheduleItem(BaseModel):
    period_number: int
    due_date: date
    grace_applied: GraceType
    opening_balance: float
    interest: float
    principal: float
    insurance_desgravamen: float
    insurance_vehicular: float
    commission: float
    balloon: float
    total_payment: float
    closing_balance: float


class IndicatorBlock(BaseModel):
    van: float
    tir_monthly: float
    tir_annual: float
    tcea: float
    cok_used: float


class SimulationResponse(BaseModel):
    loan_id: Optional[int] = None
    name: str
    currency: Currency
    amount_financed: float
    monthly_payment_base: float
    schedule: List[ScheduleItem]
    indicators: IndicatorBlock
    status: LoanStatus


class LoanListItem(BaseModel):
    id: int
    name: str
    currency: Currency
    amount_financed: float
    status: LoanStatus
    start_date: date
    created_at: datetime

    class Config:
        from_attributes = True
