from sqlalchemy import Column, Integer, String, Numeric, Enum, Boolean
from sqlalchemy.orm import relationship
from app.database import Base
from app.models.enums import VehicleCondition, Currency


class Vehicle(Base):
    __tablename__ = "vehicles"

    id = Column(Integer, primary_key=True, index=True)
    brand = Column(String(50), nullable=False)
    model = Column(String(80), nullable=False)
    year = Column(Integer, nullable=False)
    condition = Column(Enum(VehicleCondition), nullable=False, default=VehicleCondition.NEW)
    price = Column(Numeric(12, 2), nullable=False)
    price_currency = Column(Enum(Currency), nullable=False, default=Currency.PEN)
    vin = Column(String(17), unique=True, nullable=True)
    is_active = Column(Boolean, nullable=False, default=True)

    loans = relationship("Loan", back_populates="vehicle")
