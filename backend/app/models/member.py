from pydantic import BaseModel, ConfigDict

# 1. 회원 등록 및 수정 요청 Model
class MemberRequest(BaseModel):
    name: str
    age: int
    gender: str
    region: str

# 2. 회원 응답 Model
class MemberResponse(MemberRequest):
    # ORM 객체의 속성을 이용하여 응답 데이터 구성
    model_config = ConfigDict(from_attributes=True)

    member_id: int