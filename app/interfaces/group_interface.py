from pydantic import BaseModel


class GroupCreate(BaseModel):
    user_id: int
    group_name: str
    description: str | None = None


class GroupResponse(BaseModel):
    id: int
    group_name: str
    description: str | None
    created_by: int

    class Config:
        from_attributes = True


class AddMemberRequest(BaseModel):
    group_id: int
    user_id: int


class GroupMemberResponse(BaseModel):
    user_id: int
    user_name: str
    user_email: str

    class Config:
        from_attributes = True


class RemoveMemberRequest(BaseModel):
    group_id: int
    user_id: int
