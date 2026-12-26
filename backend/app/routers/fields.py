from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from auth import DB, current_user, owner
from app.models.field import Field as Column
from app.services.fields import definitions


router = APIRouter(prefix="/fields", tags=["사용자 정의 항목"])


# 1. 항목 Request Model
class Spec(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    label: str = Field(min_length=1, max_length=50)
    kind: Literal["text", "integer", "decimal", "choice", "date"]
    options: list[str] = Field(default_factory=list, max_length=50)
    required: bool = False
    visible: bool = True
    position: int = Field(default=0, ge=0, le=9999)


# 2. 항목 Response Model
class Result(Spec):
    model_config = ConfigDict(from_attributes=True)

    id: int


# 3. 현재 조직의 사용 중인 항목 조회
def find(db, org_id, field_id):
    row = db.scalar(select(Column).where(
        Column.org_id == org_id,
        Column.id == field_id,
        Column.archived.is_(False)
    ))

    if row is None:
        raise HTTPException(404, "항목을 찾을 수 없습니다.")

    return row


# 4. 항목 등록 및 수정
def save(db, row, spec):
    options = [value.strip() for value in spec.options]

    # 선택형 항목에만 선택지를 허용
    if (
        (spec.kind == "choice") != bool(options)
        or len(set(options)) != len(options)
        or any(not value or len(value) > 80 for value in options)
    ):
        raise HTTPException(
            422,
            "선택형에만 중복 없는 선택지를 입력하세요."
        )

    # 기존 항목의 자료형 변경 및 기존 선택지 제거 차단
    if row.id is not None and (
        row.kind != spec.kind
        or not set(row.options).issubset(options)
    ):
        raise HTTPException(
            409,
            "자료형 변경과 기존 선택지 삭제는 허용하지 않습니다."
        )

    # 검증된 설정값을 ORM 객체에 반영
    for key, value in spec.model_dump().items():
        setattr(row, key, value)

    row.options = options

    db.add(row)

    try:
        db.flush()
    except IntegrityError as exc:
        # 동일 조직의 항목명 중복 제약 조건 확인
        if getattr(
            getattr(exc.orig, "diag", None),
            "constraint_name",
            None
        ) == "uq_org_label":
            raise HTTPException(
                409,
                "이미 사용한 항목명입니다. 보관된 이름도 확인하세요."
            ) from exc

        raise

    return row


# 5. 항목 조회(owner, viewer)
@router.get("", response_model=list[Result])
def read(user=Depends(current_user), db=DB):
    return definitions(db, user.org_id)


# 6. 항목 등록(owner)
@router.post("", status_code=201, response_model=Result)
def create(spec: Spec, user=Depends(owner), db=DB):
    return save(db, Column(org_id=user.org_id), spec)


# 7. 항목 수정(owner)
@router.put("/{field_id}", response_model=Result)
def update(field_id: int, spec: Spec, user=Depends(owner), db=DB):
    return save(db, find(db, user.org_id, field_id), spec)


# 8. 항목 보관(owner)
# 실제 삭제하지 않고 사용 종료 상태로 변경
@router.delete("/{field_id}")
def archive(field_id: int, user=Depends(owner), db=DB):
    find(db, user.org_id, field_id).archived = True

    return {"message": "보관되었습니다."}