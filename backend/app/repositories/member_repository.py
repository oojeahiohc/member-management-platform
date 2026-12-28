from sqlalchemy import select

from app.models.member_entity import Member


# 1. 조직별 회원 목록 조회
def find_all(db, org_id, active=True):
    query = select(Member).where(
        Member.org_id == org_id,
        Member.active == active
    ).order_by(Member.member_id)

    return db.scalars(query).all()


# 2. 조직별 회원 상세 조회
def find_by_id(db, org_id, member_id, *, for_update=False):
    query = select(Member).where(
        Member.org_id == org_id,
        Member.member_id == member_id
    )
    if for_update:
        # 버전 확인과 저장 사이에 다른 요청이 같은 회원을 변경하지 못하도록 잠금
        query = query.with_for_update().execution_options(populate_existing=True)

    return db.scalar(query)


# 3. 회원 등록
def create(db, org_id, member):
    row = Member(
        org_id=org_id,
        **member.model_dump()
    )

    db.add(row)
    db.flush()

    return row


# 4. 회원 정보 수정
def update(row, member, field_ids):
    # 공통 입력 항목 수정
    for key, value in member.model_dump(exclude={"extra", "version"}).items():
        setattr(row, key, value)

    # 보관된 사용자 정의 항목의 기존 입력값 유지
    archived_values = {
        key: value
        for key, value in row.extra.items()
        if key not in field_ids
    }

    # 새로운 Dictionary를 할당하여 SQLAlchemy의 변경 감지 유도
    row.extra = {**archived_values, **member.extra}


# 5. 회원 활성화 상태 변경
def set_active(db, org_id, member_id, active):
    row = find_by_id(db, org_id, member_id)

    if row is None:
        return False

    row.active = active

    return True
