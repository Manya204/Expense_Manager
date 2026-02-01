from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import logging
from app.db.session import SessionLocal
from app.interfaces.user_interface import UserCreate, UserLogin, UserResponse
from app.services import user_service

logger = logging.getLogger(__name__)
router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/register", response_model=UserResponse)
def register(user: UserCreate, db: Session = Depends(get_db)):
    try:
        new_user = user_service.register_user(
            db, user.user_name, user.user_email, user.password
        )
        logger.info(
            f"[Register] User created: user_id={new_user.id}, email={new_user.user_email}"
        )
        return new_user
    except ValueError as e:
        logger.error(f"[Register] User registration failed: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/login", response_model=UserResponse)
def login(user: UserLogin, db: Session = Depends(get_db)):
    try:
        logged_in_user = user_service.login_user(db, user.user_email, user.password)
        logger.info(
            f"[Login] User logged in: user_id={logged_in_user.id}, email={logged_in_user.user_email}"
        )
        return logged_in_user
    except ValueError as e:
        logger.error(f"[Login] Login failed: email={user.user_email}, error={str(e)}")
        raise HTTPException(status_code=401, detail=str(e))


@router.get("/find-user", response_model=UserResponse)
def find_user(email: str, db: Session = Depends(get_db)):
    user = user_service.find_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {"id": user.id, "user_name": user.user_name, "user_email": user.user_email}
