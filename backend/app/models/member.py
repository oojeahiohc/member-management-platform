from pydantic import BaseModel

# 1. 회원 등록 및 수정 요청 Model
class MemberRequest(BaseModel):
    name: str
    age: int
    gender: str
    region: str

# 2. 회원 응답 Model
# MemberRequest를 상속받아 회원 번호 추가
class MemberResponse(MemberRequest):
    member_id: int
