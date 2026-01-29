from sqlalchemy import Column, Integer, String, DateTime, func
from app.db.base import Base


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    user_name = Column(String(100), nullable=False)
    password_hash = Column(String(255), nullable=False)
    user_email = Column(String(255), unique=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
