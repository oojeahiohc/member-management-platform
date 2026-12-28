import math
from datetime import date

from fastapi import HTTPException
from sqlalchemy import select

from app.models.field import Field


# 1. 현재 조직의 항목 조회(기본값은 사용 중인 항목)
def definitions(db, org_id, *, archived=False):
    query = select(Field).where(
        Field.org_id == org_id,
        Field.archived.is_(archived)
    ).order_by(Field.position, Field.id)

    return db.scalars(query).all()


# 2. 자료형별 유효성 검사
def valid(field, value):
    if field.kind == "text":
        return isinstance(value, str) and len(value) <= 255

    # Boolean과 정수를 구분
    if field.kind == "integer":
        return type(value) is int and 0 <= value <= 2147483647

    # 정수와 소수를 허용하고 무한대 및 NaN 제외
    if field.kind == "decimal":
        return (
            type(value) in (int, float)
            and 0 <= value <= 1e9
            and math.isfinite(value)
        )

    # 정의된 선택지만 허용
    if field.kind == "choice":
        return isinstance(value, str) and value in field.options

    # YYYY-MM-DD 형식 및 실제 날짜 검사
    if field.kind == "date" and isinstance(value, str):
        try:
            return date.fromisoformat(value).isoformat() == value
        except ValueError:
            return False

    return False


# 3. 사용자 정의 항목 입력값 검증
def clean_values(fields, values):
    # JSON Key는 문자열이므로 항목 ID를 문자열로 변환
    allowed = {str(field.id): field for field in fields}

    # 다른 조직 또는 보관된 항목의 입력 차단
    if values.keys() - allowed.keys():
        raise HTTPException(
            status_code=422,
            detail="사용할 수 없는 항목입니다. 새로고침하세요."
        )

    result = {}

    for key, field in allowed.items():
        value = values.get(key)

        if isinstance(value, str):
            value = value.strip()

        # 숫자 0과 미입력 구분
        if value is None or value == "":
            if field.required:
                raise HTTPException(
                    status_code=422,
                    detail=f"{field.label} 항목은 필수입니다."
                )

            continue

        # 자료형 및 입력 조건 검사
        if not valid(field, value):
            raise HTTPException(
                status_code=422,
                detail=f"{field.label} 값을 확인하세요."
            )

        result[key] = value

    return result
