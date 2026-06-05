from sqlalchemy import (
    Column, Integer, String, Numeric, Date, Enum, ForeignKey, DateTime, func, CheckConstraint
)
from sqlalchemy.orm import relationship
from app.database import Base
from app.models.enums import Currency, LoanStatus


class Loan(Base):
    __tablename__ = "loans"
    __table_args__ = (
        CheckConstraint("amount_financed > 0", name="ck_loan_amount"),
        CheckConstraint("down_payment >= 0", name="ck_loan_down"),
    )

    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, ForeignKey("clients.id", ondelete="RESTRICT"), nullable=False, index=True)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id", ondelete="RESTRICT"), nullable=False)
    plan_id = Column(Integer, ForeignKey("loan_plans.id", ondelete="RESTRICT"), nullable=False)

    name = Column(String(120), nullable=False, comment="Etiqueta de simulación")
    down_payment = Column(Numeric(12, 2), nullable=False)
    amount_financed = Column(Numeric(12, 2), nullable=False)
    currency = Column(Enum(Currency), nullable=False)
    exchange_rate = Column(Numeric(10, 4), nullable=True, comment="Tipo cambio si moneda USD")

    start_date = Column(Date, nullable=False)
    status = Column(Enum(LoanStatus), nullable=False, default=LoanStatus.DRAFT)

    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    client = relationship("Client", back_populates="loans")
    vehicle = relationship("Vehicle", back_populates="loans")
    plan = relationship("LoanPlan", back_populates="loans")
    schedule = relationship("PaymentSchedule", back_populates="loan", cascade="all, delete-orphan")
    indicators = relationship("IndicatorResult", back_populates="loan", cascade="all, delete-orphan")
