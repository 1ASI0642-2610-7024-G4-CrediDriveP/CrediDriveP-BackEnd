from sqlalchemy import Column, Integer, String, Numeric, Date, ForeignKey, CHAR
from sqlalchemy.orm import relationship
from app.database import Base


class Client(Base):
    __tablename__ = "clients"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    dni = Column(CHAR(8), unique=True, nullable=False, index=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    birth_date = Column(Date, nullable=True)
    phone = Column(String(20), nullable=True)
    monthly_income = Column(Numeric(12, 2), nullable=False)
    credit_score = Column(Integer, nullable=True)

    user = relationship("User", back_populates="client")
    loans = relationship("Loan", back_populates="client")
