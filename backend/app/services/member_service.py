from app.repositories import member_repository as repo


class MemberNotFound(Exception):
    pass


class InvalidName(Exception):
    pass


# 1. 회원 이름 유효성 검사
def validate(member):
    member.name = member.name.strip()

    if not member.name:
        raise InvalidName()


# 2. 회원 목록 조회
def get_members(db, org_id, active=True):
    return repo.find_all(db, org_id, active)


# 3. 회원 상세 조회
def get_member(db, org_id, member_id):
    member = repo.find_by_id(db, org_id, member_id)

    if member is None:
        raise MemberNotFound()

    return member


# 4. 회원 등록
def create_member(db, org_id, member):
    validate(member)

    return repo.create(db, org_id, member)


# 5. 회원 수정
def update_member(db, org_id, member_id, member):
    validate(member)

    if not repo.update(db, org_id, member_id, member):
        raise MemberNotFound()

    return {"message": "수정되었습니다."}


# 6. 회원 활성화 상태 변경
def set_member_active(db, org_id, member_id, active):
    if not repo.set_active(db, org_id, member_id, active):
        raise MemberNotFound()

    message = "활성화되었습니다." if active else "비활성화되었습니다."

    return {
        "message": message,
        "active": active
    }