from sqlalchemy import func, select, update as sql_update

from app.models.account import Organization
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
    # 같은 조직에서 동시에 회원을 등록할 때 번호 계산을 직렬화
    if db.get_bind().dialect.name == "sqlite":
        # SQLite는 FOR UPDATE를 지원하지 않으므로 먼저 쓰기 잠금 획득
        db.execute(
            sql_update(Organization).where(Organization.id == org_id)
            .values(name=Organization.name)
        )
    else:
        db.scalar(
            select(Organization.id).where(Organization.id == org_id).with_for_update()
        )

    # 비활성 회원도 포함하여 이미 부여한 번호를 유지
    member_no = db.scalar(
        select(func.coalesce(func.max(Member.member_no), 0) + 1)
        .where(Member.org_id == org_id)
    )

    row = Member(
        org_id=org_id,
        member_no=member_no,
        **member.model_dump()
    )

    db.add(row)
    db.flush()

    return row


# 4. 회원 정보 수정
def update(row, member, field_ids, year):
    # 공통 입력 항목 수정
    for key, value in member.model_dump(exclude={"age", "extra", "version"}).items():
        setattr(row, key, value)

    # 나이를 직접 수정한 경우 현재 연도를 새로운 기준 연도로 저장
    if member.age != row.age + year - row.age_base_year:
        row.age = member.age
        row.age_base_year = year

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
