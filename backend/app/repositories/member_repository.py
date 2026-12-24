from sqlalchemy import select

from app.models.member_entity import Member

# 1. 전체 회원 조회
def find_all(db):
    # 회원 번호 기준으로 정렬한 Member 객체 목록 반환
    return db.scalars(
        select(Member).order_by(Member.member_id)
    ).all()


# 2. 회원 상세 조회
def find_by_id(db, member_id):
    # Primary Key를 기준으로 회원 조회
    return db.get(Member, member_id)


# 3. 회원 등록
def create(db, member):
    # Pydantic Model을 Dictionary로 변환하여 ORM 객체 생성
    row = Member(**member.model_dump())

    # 생성한 객체를 Session에 추가
    db.add(row)

    # INSERT 실행 및 자동 생성된 회원 번호 반영
    db.flush()

    return row


# 4. 회원 수정
def update(db, member_id, member):
    row = find_by_id(db, member_id)

    # 수정할 회원이 존재하지 않으면 False 반환
    if row is None:
        return False

    # 요청 데이터의 Key를 이용하여 객체 속성값 변경
    # Session이 변경 사항을 추적하여 UPDATE 실행
    for key, value in member.model_dump().items():
        setattr(row, key, value)

    return True


# 5. 회원 삭제
def delete(db, member_id):
    row = find_by_id(db, member_id)

    if row is None:
        return False

    # 객체를 삭제 대상으로 지정
    db.delete(row)

    return True