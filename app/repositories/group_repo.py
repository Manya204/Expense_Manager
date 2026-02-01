from sqlalchemy.orm import Session
from app.models.group import Group
from app.models.group_member import GroupMember
from app.models.user import User


def create_group(db: Session, user_id: int, name: str, description: str | None = None):
    group = Group(group_name=name, description=description, created_by=user_id)
    db.add(group)
    db.commit()
    db.refresh(group)
    return group


def add_member(db: Session, group_id: int, user_id: int):
    member = GroupMember(group_id=group_id, user_id=user_id)
    db.add(member)
    db.commit()
    db.refresh(member)
    return member


def get_groups_by_user(db: Session, user_id: int):
    from sqlalchemy import or_

    return (
        db.query(Group)
        .filter(
            or_(
                Group.created_by == user_id,
                Group.id.in_(
                    db.query(GroupMember.group_id).filter(
                        GroupMember.user_id == user_id
                    )
                ),
            )
        )
        .distinct()
        .all()
    )


def get_group_members(db: Session, group_id: int):
    return (
        db.query(User)
        .join(GroupMember, User.id == GroupMember.user_id)
        .filter(GroupMember.group_id == group_id)
        .all()
    )


def remove_member(db: Session, group_id: int, user_id: int):
    member = (
        db.query(GroupMember)
        .filter(GroupMember.group_id == group_id, GroupMember.user_id == user_id)
        .first()
    )
    if member:
        db.delete(member)
        db.commit()
        return True
    return False
