from sqlalchemy import select

from app.models.member_entity import Member


# 1. 소속 조직의 전체 회원 조회
def find_all(db, org_id):
    query = (
        select(Member)
        .where(Member.org_id == org_id)
        .order_by(Member.member_id)
    )

    return db.scalars(query).all()


# 2. 소속 조직의 특정 회원 조회
def find_by_id(db, org_id, member_id):
    return db.scalar(
        select(Member).where(
            Member.org_id == org_id,
            Member.member_id == member_id
        )
    )


# 3. 현재 조직에 회원 등록
def create(db, org_id, member):
    row = Member(org_id=org_id, **member.model_dump())

    db.add(row)
    db.flush()

    return row


# 4. 현재 조직의 회원만 수정
def update(db, org_id, member_id, member):
    row = find_by_id(db, org_id, member_id)

    if row is None:
        return False

    for key, value in member.model_dump().items():
        setattr(row, key, value)

    return True


# 5. 현재 조직의 회원만 삭제
def delete(db, org_id, member_id):
    row = find_by_id(db, org_id, member_id)

    if row is None:
        return False

    db.delete(row)

    return True