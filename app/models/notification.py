from sqlalchemy import Column, Integer, Text, DateTime, ForeignKey, Enum, func
from app.db.base import Base
import enum


class NotificationTypeEnum(enum.Enum):
    expense_added = "expense_added"
    settlement_due = "settlement_due"
    group_update = "group_update"


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    group_id = Column(Integer, ForeignKey("groups.id"))
    expense_id = Column(Integer, ForeignKey("expenses.id"))
    type = Column(Enum(NotificationTypeEnum), nullable=False)
    message = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
