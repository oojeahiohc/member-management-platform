from sqlalchemy import select

from app.database import engine, SessionLocal
from app.models.account import Account
from app.models.member_entity import Member


# 1. 개발용 Database 확인
if (
    engine.dialect.name != "postgresql"
    or engine.url.database != "member_dev"
):
    raise SystemExit("개발용 PostgreSQL Database에 연결하세요.")


with SessionLocal.begin() as db:
    # 2. 기본 조직 ID 조회
    org_id = db.scalar(
        select(Account.org_id).where(Account.username == "admin")
    )

    if org_id is None:
        raise RuntimeError("기존 admin 계정을 확인하세요.")

    # 3. 기본 조직에 회원이 없는 경우에만 초기 데이터 등록
    if db.scalar(
        select(Member.member_id)
        .where(Member.org_id == org_id)
        .limit(1)
    ) is None:
        db.add(
            Member(
                org_id=org_id,
                name="홍길동",
                age=28,
                gender="남성",
                region="대구"
            )
        )