from pydantic import BaseModel, Field, condecimal
from typing import Optional
from app.models.enums import VehicleCondition, Currency


class VehicleBase(BaseModel):
    brand: str = Field(..., min_length=1, max_length=50)
    model: str = Field(..., min_length=1, max_length=80)
    year: int = Field(..., ge=1990, le=2030)
    condition: VehicleCondition = VehicleCondition.NEW
    price: condecimal(gt=0, max_digits=12, decimal_places=2)
    price_currency: Currency = Currency.PEN
    vin: Optional[str] = Field(None, max_length=17)


class VehicleCreate(VehicleBase):
    pass


class VehicleResponse(VehicleBase):
    id: int
    is_active: bool

    class Config:
        from_attributes = True
