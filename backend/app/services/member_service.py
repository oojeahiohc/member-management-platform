from app.repositories import member_repository as repo

# 1. 사용자 정의 예외
class MemberNotFound(Exception):
    pass

class InvalidName(Exception):
    pass


# 2. 회원 이름 유효성 검사
def validate(member):
    member.name = member.name.strip()

    # 공백 제거 후 이름이 비어 있으면 예외 발생
    if not member.name:
        raise InvalidName()


# 3. 전체 회원 조회
def get_members(db):
    return repo.find_all(db)


# 4. 회원 상세 조회
def get_member(db, member_id):
    member = repo.find_by_id(db, member_id)

    # 회원이 존재하지 않으면 예외 발생
    if member is None:
        raise MemberNotFound()

    return member


# 5. 회원 등록
def create_member(db, member):
    validate(member)

    return repo.create(db, member)


# 6. 회원 수정
def update_member(db, member_id, member):
    validate(member)

    # 수정할 회원이 존재하지 않으면 예외 발생
    if not repo.update(db, member_id, member):
        raise MemberNotFound()

    return {"message": "수정되었습니다."}


# 7. 회원 삭제
def delete_member(db, member_id):
    # 삭제할 회원이 존재하지 않으면 예외 발생
    if not repo.delete(db, member_id):
        raise MemberNotFound()

    return {"message": "삭제되었습니다."}