from sqlalchemy import Column, Integer, Numeric, ForeignKey, DateTime, func
from sqlalchemy.orm import relationship
from app.database import Base


class IndicatorResult(Base):
    __tablename__ = "indicator_results"

    id = Column(Integer, primary_key=True, index=True)
    loan_id = Column(Integer, ForeignKey("loans.id", ondelete="CASCADE"), nullable=False, index=True)

    van = Column(Numeric(16, 4), nullable=False, comment="VAN desde perspectiva deudor")
    tir_monthly = Column(Numeric(10, 8), nullable=False)
    tir_annual = Column(Numeric(10, 8), nullable=False)
    tcea = Column(Numeric(10, 8), nullable=False, comment="Tasa Costo Efectivo Anual")
    cok_used = Column(Numeric(10, 8), nullable=False)

    calculated_at = Column(DateTime, server_default=func.now(), nullable=False)

    loan = relationship("Loan", back_populates="indicators")
