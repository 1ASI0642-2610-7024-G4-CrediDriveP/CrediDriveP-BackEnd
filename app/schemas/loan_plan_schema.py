from pydantic import BaseModel, Field, condecimal, model_validator
from typing import Optional, List
from app.models.enums import (
    Currency, RateType, CapitalizationPeriod, GraceType, PaymentMethod
)


class LoanPlanBase(BaseModel):
    name: str = Field(..., max_length=120)
    currency: Currency
    rate_type: RateType = RateType.TEA
    interest_rate: condecimal(ge=0, le=1, max_digits=8, decimal_places=6)
    capitalization: CapitalizationPeriod = CapitalizationPeriod.MONTHLY
    term_months: int = Field(..., gt=0, le=84)
    grace_type: GraceType = GraceType.NONE
    grace_months: int = Field(0, ge=0)
    payment_method: PaymentMethod = PaymentMethod.FRENCH
    balloon_percentage: Optional[condecimal(ge=0, le=1, max_digits=5, decimal_places=4)] = None
    cok_annual: condecimal(ge=0, le=1, max_digits=8, decimal_places=6)

    @model_validator(mode="after")
    def _validate(self):
        if self.grace_months > self.term_months // 3:
            raise ValueError("grace_months no debe superar 1/3 del plazo")
        if self.payment_method == PaymentMethod.FRENCH_BALLOON and self.balloon_percentage is None:
            raise ValueError("balloon_percentage requerido para FRENCH_BALLOON")
        if self.grace_type == GraceType.NONE and self.grace_months > 0:
            raise ValueError("grace_months debe ser 0 si grace_type es NONE")
        return self


class LoanPlanCreate(LoanPlanBase):
    insurance_ids: List[int] = []
    commission_ids: List[int] = []


class LoanPlanResponse(LoanPlanBase):
    id: int
    is_active: bool

    class Config:
        from_attributes = True
