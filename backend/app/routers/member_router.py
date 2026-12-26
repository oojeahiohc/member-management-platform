from fastapi import APIRouter, Depends

from auth import AuthContext, DB, current_user, owner
from app.models.member import (
    MemberRequest,
    MemberResponse,
    MemberStatusRequest
)
from app.services import member_service as service

router = APIRouter(prefix="/members", tags=["회원"])


# 1. 회원 목록 조회
@router.get("", response_model=list[MemberResponse])
def get_members(
    active: bool = True,
    user: AuthContext = Depends(current_user),
    db=DB
):
    return service.get_members(db, user.org_id, active)


# 2. 회원 상세 조회
@router.get("/{member_id}", response_model=MemberResponse)
def get_member(
    member_id: int,
    user: AuthContext = Depends(current_user),
    db=DB
):
    return service.get_member(db, user.org_id, member_id)


# 3. 회원 등록
@router.post("", status_code=201, response_model=MemberResponse)
def create_member(
    member: MemberRequest,
    user: AuthContext = Depends(owner),
    db=DB
):
    return service.create_member(db, user.org_id, member)


# 4. 회원 수정
@router.put("/{member_id}")
def update_member(
    member_id: int,
    member: MemberRequest,
    user: AuthContext = Depends(owner),
    db=DB
):
    return service.update_member(db, user.org_id, member_id, member)


# 5. 회원 활성화 및 비활성화
@router.patch("/{member_id}/status")
def update_status(
    member_id: int,
    body: MemberStatusRequest,
    user: AuthContext = Depends(owner),
    db=DB
):
    return service.set_member_active(
        db,
        user.org_id,
        member_id,
        body.active
    )


# 6. 기존 Frontend 요청 호환
@router.delete("/{member_id}")
def deactivate_member(
    member_id: int,
    user: AuthContext = Depends(owner),
    db=DB
):
    return service.set_member_active(
        db,
        user.org_id,
        member_id,
        False
    )