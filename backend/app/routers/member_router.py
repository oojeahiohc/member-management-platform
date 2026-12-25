from fastapi import APIRouter, Depends

from auth import AuthContext, DB, current_user, owner
from app.models.member import MemberRequest, MemberResponse
from app.services import member_service as service

router = APIRouter(prefix="/members", tags=["회원"])


# 1. 전체 회원 조회(owner, viewer)
@router.get("", response_model=list[MemberResponse])
def get_members(user: AuthContext = Depends(current_user), db=DB):
    return service.get_members(db, user.org_id)


# 2. 회원 상세 조회(owner, viewer)
@router.get("/{member_id}", response_model=MemberResponse)
def get_member(
    member_id: int,
    user: AuthContext = Depends(current_user),
    db=DB
):
    return service.get_member(db, user.org_id, member_id)


# 3. 회원 등록(owner)
@router.post("", status_code=201, response_model=MemberResponse)
def create_member(
    member: MemberRequest,
    user: AuthContext = Depends(owner),
    db=DB
):
    return service.create_member(db, user.org_id, member)


# 4. 회원 수정(owner)
@router.put("/{member_id}")
def update_member(
    member_id: int,
    member: MemberRequest,
    user: AuthContext = Depends(owner),
    db=DB
):
    return service.update_member(db, user.org_id, member_id, member)


# 5. 회원 삭제(owner)
@router.delete("/{member_id}")
def delete_member(
    member_id: int,
    user: AuthContext = Depends(owner),
    db=DB
):
    return service.delete_member(db, user.org_id, member_id)