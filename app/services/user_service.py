import bcrypt
from sqlalchemy.orm import Session
from app.repositories import user_repo


def hash_password(password: str) -> str:
    # because Bcrypt has a 72-byte limit
    password_bytes = password[:72].encode("utf-8")
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password_bytes, salt).decode("utf-8")


def verify_password(password: str, hashed: str) -> bool:
    password_bytes = password[:72].encode("utf-8")
    return bcrypt.checkpw(password_bytes, hashed.encode("utf-8"))


def register_user(db: Session, user_name: str, user_email: str, password: str):
    existing = user_repo.get_user_by_email(db, user_email)
    if existing:
        raise ValueError("Email already registered")
    return user_repo.create_user(db, user_name, user_email, hash_password(password))


def login_user(db: Session, user_email: str, password: str):
    user = user_repo.get_user_by_email(db, user_email)
    if not user or not verify_password(password, user.password_hash):
        raise ValueError("Invalid credentials")
    return user


def find_user_by_email(db: Session, email: str):
    user = user_repo.get_user_by_email(db, email)
    if not user:
        return None
    return user
