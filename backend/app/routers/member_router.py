from fastapi import APIRouter, Depends

from auth import current_user
from app.database import get_db
from app.models.member import MemberRequest, MemberResponse
from app.services import member_service as service

# 1. 회원 Router 설정 및 공통 인증 적용
router = APIRouter(
    prefix="/members", # 회원 API 공통 경로
    tags=["회원"], # Swagger UI 그룹
    dependencies=[Depends(current_user)] # JWT, Origin 및 CSRF 검증
)

# 2. Database 연결 의존성 설정
DB = Depends(get_db, scope="function")

# 3. 전체 회원 조회: GET /members
@router.get("", response_model=list[MemberResponse])
def get_members(db=DB):
    return service.get_members(db)


# 4. 회원 상세 조회: GET /members/{member_id}
@router.get("/{member_id}", response_model=MemberResponse)
def get_member(member_id: int, db=DB):
    return service.get_member(db, member_id)


# 5. 회원 등록: POST /members
@router.post("", status_code=201, response_model=MemberResponse)
def create_member(member: MemberRequest, db=DB):
    return service.create_member(db, member)


# 6. 회원 수정: PUT /members/{member_id}
@router.put("/{member_id}")
def update_member(member_id: int, member: MemberRequest, db=DB):
    return service.update_member(db, member_id, member)


# 7. 회원 삭제: DELETE /members/{member_id}
@router.delete("/{member_id}")
def delete_member(member_id: int, db=DB):
    return service.delete_member(db, member_id)