from sqlalchemy.orm import Session
from app.models.user import User


def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.user_email == email).first()


def create_user(db: Session, user_name: str, user_email: str, password_hash: str):
    user = User(user_name=user_name, user_email=user_email, password_hash=password_hash)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
