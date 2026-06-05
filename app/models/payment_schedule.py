from sqlalchemy import (
    Column, Integer, Numeric, Date, ForeignKey, Enum, Boolean, UniqueConstraint
)
from sqlalchemy.orm import relationship
from app.database import Base
from app.models.enums import GraceType


class PaymentSchedule(Base):
    __tablename__ = "payment_schedules"
    __table_args__ = (
        UniqueConstraint("loan_id", "period_number", name="uq_schedule_loan_period"),
    )

    id = Column(Integer, primary_key=True, index=True)
    loan_id = Column(Integer, ForeignKey("loans.id", ondelete="CASCADE"), nullable=False, index=True)

    period_number = Column(Integer, nullable=False)
    due_date = Column(Date, nullable=False)
    grace_applied = Column(Enum(GraceType), nullable=False, default=GraceType.NONE)

    opening_balance = Column(Numeric(14, 2), nullable=False)
    interest = Column(Numeric(14, 2), nullable=False, default=0)
    principal = Column(Numeric(14, 2), nullable=False, default=0)
    insurance_desgravamen = Column(Numeric(12, 2), nullable=False, default=0)
    insurance_vehicular = Column(Numeric(12, 2), nullable=False, default=0)
    commission = Column(Numeric(12, 2), nullable=False, default=0)
    balloon = Column(Numeric(14, 2), nullable=False, default=0)
    total_payment = Column(Numeric(14, 2), nullable=False)
    closing_balance = Column(Numeric(14, 2), nullable=False)

    is_paid = Column(Boolean, nullable=False, default=False)

    loan = relationship("Loan", back_populates="schedule")
