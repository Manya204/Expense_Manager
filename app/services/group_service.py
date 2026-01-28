from sqlalchemy.orm import Session
from app.repositories import group_repo

def create_group(db: Session, user_id: int, name: str, description: str | None = None):
    group = group_repo.create_group(db, user_id, name, description)
    group_repo.add_member(db, group.id, user_id)
    return group

def add_member(db: Session, group_id: int, user_id: int):
    return group_repo.add_member(db, group_id, user_id)

def get_user_groups(db: Session, user_id: int):
    return group_repo.get_groups_by_user(db, user_id)

def get_group_members(db: Session, group_id: int): 
    return group_repo.get_group_members(db, group_id)