from sqlalchemy import select

from app.models.member_entity import Member


# 1. 조직 및 활성화 상태별 회원 조회
def find_all(db, org_id, active=True):
    query = (
        select(Member)
        .where(
            Member.org_id == org_id,
            Member.active == active
        )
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


# 3. 회원 등록
def create(db, org_id, member):
    row = Member(org_id=org_id, **member.model_dump())

    db.add(row)
    db.flush()

    return row


# 4. 회원 수정
def update(db, org_id, member_id, member):
    row = find_by_id(db, org_id, member_id)

    if row is None:
        return False

    for key, value in member.model_dump().items():
        setattr(row, key, value)

    return True


# 5. 회원 활성화 상태 변경
def set_active(db, org_id, member_id, active):
    row = find_by_id(db, org_id, member_id)

    if row is None:
        return False

    # 회원 데이터는 유지하고 활성화 상태만 변경
    row.active = active

    return True