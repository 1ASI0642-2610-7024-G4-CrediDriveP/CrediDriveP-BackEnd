from sqlalchemy import Column, Integer, String, Numeric, Enum, Boolean
from sqlalchemy.orm import relationship
from app.database import Base
from app.models.enums import CommissionPeriodicity


class Commission(Base):
    __tablename__ = "commissions"

    id = Column(Integer, primary_key=True, index=True)
    concept = Column(String(100), nullable=False)
    amount = Column(Numeric(12, 2), nullable=False)
    periodicity = Column(Enum(CommissionPeriodicity), nullable=False)
    is_active = Column(Boolean, nullable=False, default=True)

    plan_links = relationship("LoanPlanCommission", back_populates="commission")
