from sqlalchemy import Column, Integer, Text, Date, DECIMAL, ForeignKey, Enum
from sqlalchemy.orm import relationship
from app.db.base import Base
import enum


class SplitTypeEnum(enum.Enum):
    equal = "equal"
    custom = "custom"
    percentage = "percentage"


class Expense(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)
    group_id = Column(Integer, ForeignKey("groups.id"), nullable=False)
    paid_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    description = Column(Text)
    amount = Column(DECIMAL(10, 2), nullable=False)
    split_type = Column(Enum(SplitTypeEnum), nullable=False)
    expense_date = Column(Date, nullable=False)

    splits = relationship("ExpenseSplit", back_populates="expense")
