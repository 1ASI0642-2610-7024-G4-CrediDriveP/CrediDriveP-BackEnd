from sqlalchemy import (
    Column, Integer, String, Numeric, Enum, Boolean, CheckConstraint, ForeignKey
)
from sqlalchemy.orm import relationship
from app.database import Base
from app.models.enums import (
    Currency, RateType, CapitalizationPeriod, GraceType, PaymentMethod
)


class LoanPlan(Base):
    __tablename__ = "loan_plans"
    __table_args__ = (
        CheckConstraint("interest_rate >= 0 AND interest_rate <= 1", name="ck_loan_plan_rate"),
        CheckConstraint("term_months > 0 AND term_months <= 84", name="ck_loan_plan_term"),
        CheckConstraint("grace_months >= 0", name="ck_loan_plan_grace"),
    )

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    currency = Column(Enum(Currency), nullable=False)
    rate_type = Column(Enum(RateType), nullable=False, default=RateType.TEA)
    interest_rate = Column(Numeric(8, 6), nullable=False, comment="Tasa anual decimal, ej 0.1450 = 14.50%")
    capitalization = Column(Enum(CapitalizationPeriod), nullable=False, default=CapitalizationPeriod.MONTHLY)
    term_months = Column(Integer, nullable=False)
    grace_type = Column(Enum(GraceType), nullable=False, default=GraceType.NONE)
    grace_months = Column(Integer, nullable=False, default=0)
    payment_method = Column(Enum(PaymentMethod), nullable=False, default=PaymentMethod.FRENCH)
    balloon_percentage = Column(Numeric(5, 4), nullable=True, comment="0.30 = 30% precio como cuota final")
    cok_annual = Column(Numeric(8, 6), nullable=False, comment="COK para VAN, decimal anual")
    is_active = Column(Boolean, nullable=False, default=True)

    insurances = relationship("LoanPlanInsurance", back_populates="plan", cascade="all, delete-orphan")
    commissions = relationship("LoanPlanCommission", back_populates="plan", cascade="all, delete-orphan")
    loans = relationship("Loan", back_populates="plan")


class LoanPlanInsurance(Base):
    __tablename__ = "loan_plan_insurances"

    plan_id = Column(Integer, ForeignKey("loan_plans.id", ondelete="CASCADE"), primary_key=True)
    insurance_id = Column(Integer, ForeignKey("insurances.id", ondelete="CASCADE"), primary_key=True)

    plan = relationship("LoanPlan", back_populates="insurances")
    insurance = relationship("Insurance", back_populates="plan_links")


class LoanPlanCommission(Base):
    __tablename__ = "loan_plan_commissions"

    plan_id = Column(Integer, ForeignKey("loan_plans.id", ondelete="CASCADE"), primary_key=True)
    commission_id = Column(Integer, ForeignKey("commissions.id", ondelete="CASCADE"), primary_key=True)

    plan = relationship("LoanPlan", back_populates="commissions")
    commission = relationship("Commission", back_populates="plan_links")
