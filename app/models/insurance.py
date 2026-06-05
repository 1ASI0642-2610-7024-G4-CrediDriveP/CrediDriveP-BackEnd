from sqlalchemy import Column, Integer, String, Numeric, Enum, Boolean
from sqlalchemy.orm import relationship
from app.database import Base
from app.models.enums import InsuranceType, InsuranceBase


class Insurance(Base):
    __tablename__ = "insurances"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    type = Column(Enum(InsuranceType), nullable=False)
    rate = Column(Numeric(8, 6), nullable=False, comment="Tasa mensual decimal, ej 0.000280")
    base = Column(Enum(InsuranceBase), nullable=False)
    is_mandatory = Column(Boolean, nullable=False, default=True)
    is_active = Column(Boolean, nullable=False, default=True)

    plan_links = relationship("LoanPlanInsurance", back_populates="insurance")
