import hashlib
import json

from app.models.member import MemberDetailResponse, MemberResponse
from app.repositories import member_repository as repo
from app.services.fields import clean_values, definitions


class MemberNotFound(Exception):
    pass


class MemberConflict(Exception):
    pass


class InvalidName(Exception):
    pass


# 1. 회원 입력값 검증
def validate(member, fields):
    member.name = member.name.strip()

    if not member.name:
        raise InvalidName()

    member.extra = clean_values(fields, member.extra)


def _field_ids(fields):
    return {str(field.id) for field in fields}


# 2. 회원 Response 생성
def present(row, field_ids):
    data = MemberResponse.model_validate(row)

    # 보관된 항목의 입력값을 API 응답에서 제외
    data.extra = {
        key: value
        for key, value in row.extra.items()
        if key in field_ids
    }

    return data


def _detail(row, field_ids):
    # JSON 항목의 순서가 달라도 같은 회원 정보에는 같은 버전을 부여
    data = present(row, field_ids).model_dump(mode="json")
    snapshot = json.dumps(data, sort_keys=True).encode()
    version = hashlib.sha256(snapshot).hexdigest()
    return MemberDetailResponse(**data, version=version)


# 3. 회원 존재 여부 확인
def require_member(db, org_id, member_id, *, for_update=False):
    row = repo.find_by_id(db, org_id, member_id, for_update=for_update)

    if row is None:
        raise MemberNotFound()

    return row


# 4. 회원 목록 조회
def get_members(db, org_id, active=True):
    # 사용 중인 항목 ID를 한 번 조회하여 모든 회원에게 적용
    field_ids = _field_ids(definitions(db, org_id))

    return [
        present(row, field_ids)
        for row in repo.find_all(db, org_id, active)
    ]


# 5. 회원 상세 조회
def get_member(db, org_id, member_id):
    row = require_member(db, org_id, member_id)

    field_ids = _field_ids(definitions(db, org_id))

    return _detail(row, field_ids)


# 6. 회원 등록
def create_member(db, org_id, member):
    validate(member, definitions(db, org_id))

    return repo.create(db, org_id, member)


# 7. 회원 수정
def update_member(db, org_id, member_id, member):
    row = require_member(db, org_id, member_id, for_update=True)
    fields = definitions(db, org_id)
    field_ids = _field_ids(fields)

    if member.version != _detail(row, field_ids).version:
        raise MemberConflict()

    validate(member, fields)

    repo.update(row, member, field_ids)

    return {"message": "수정되었습니다."}


# 8. 회원 활성화 및 비활성화
def set_member_active(db, org_id, member_id, active):
    if not repo.set_active(db, org_id, member_id, active):
        raise MemberNotFound()

    return {
        "message": "활성화되었습니다." if active else "비활성화되었습니다.",
        "active": active
    }
