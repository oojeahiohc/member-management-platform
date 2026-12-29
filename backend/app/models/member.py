from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


# 1. 회원 등록 Request Model
class MemberRequest(BaseModel):
    # 정의하지 않은 입력 항목 차단
    model_config = ConfigDict(extra="forbid")

    name: str = Field(max_length=100)
    age: int = Field(ge=0, le=150)
    gender: Literal["남성", "여성"]
    region: Literal[
        "서울", "부산", "대구", "인천", "대전", "울산", "세종",
        "경기", "충청", "경상", "강원", "전라", "제주"
    ]

    # 회원별 사용자 정의 항목 입력값
    extra: dict[str, object] = Field(default_factory=dict)


# 2. 회원 수정 Request Model
# 기존 Form에서 extra를 누락하여 입력값이 사라지는 문제 방지
class MemberUpdateRequest(MemberRequest):
    age: int = Field(ge=0)
    extra: dict[str, object]
    version: str = Field(pattern=r"^[0-9a-f]{64}$")


# 3. 회원 Response Model
class MemberResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    member_id: int
    member_no: int
    name: str
    age: int
    gender: str
    region: str
    registered_date: date | None
    extra: dict[str, object]
    active: bool


# 수정 화면에서 조회한 회원 정보의 버전
class MemberDetailResponse(MemberResponse):
    version: str


# 4. 회원 활성화 상태 변경 Request Model
class MemberStatusRequest(BaseModel):
    active: bool
