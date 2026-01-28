from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.interfaces.group_interface import GroupCreate, GroupResponse, AddMemberRequest, GroupMemberResponse
from app.services import group_service

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/create", response_model=GroupResponse)
def create_group(group: GroupCreate, db: Session = Depends(get_db)):
    try:
        new_group = group_service.create_group(db, group.id, group.name, group.description)
        return new_group
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/user/{user_id}")
def get_user_groups(user_id: int, db: Session = Depends(get_db)):
    try:
        groups = group_service.get_user_groups(db, user_id)
        return groups
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/add-member")
def add_member(request: AddMemberRequest, db: Session = Depends(get_db)):
    try:
        member = group_service.add_member(db, request.group_id, request.user_id)
        return {"message": "Member added", "group_id": request.group_id, "user_id": request.user_id}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/{group_id}/members", response_model=list[GroupMemberResponse]) 
def list_group_members(group_id: int, db: Session = Depends(get_db)): 
    members = group_service.get_group_members(db, group_id) 
    if not members: 
        return [] 
    return [{"user_id": m.id, "user_name": m.user_name, "user_email": m.user_email} for m in members]