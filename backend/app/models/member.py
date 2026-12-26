from pydantic import BaseModel, ConfigDict


# 1. 회원 등록 및 수정 요청
class MemberRequest(BaseModel):
    name: str
    age: int
    gender: str
    region: str


# 2. 회원 응답
class MemberResponse(MemberRequest):
    model_config = ConfigDict(from_attributes=True)

    member_id: int
    active: bool


# 3. 회원 활성화 상태 변경 요청
class MemberStatusRequest(BaseModel):
    active: bool