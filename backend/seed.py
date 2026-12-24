from sqlalchemy import select

from app.database import engine, SessionLocal
from app.models.member_entity import Member

# 1. 연결 대상이 개발용 PostgreSQL인지 확인
if engine.dialect.name != "postgresql" or engine.url.database != "member_dev":
    raise SystemExit("개발용 PostgreSQL Database에 연결하세요.")

# 2. 개발용 초기 회원 등록
with SessionLocal.begin() as db:
    # 회원 번호를 최대 한 개 조회하여 기존 회원 존재 여부 확인
    if db.scalar(select(Member.member_id).limit(1)) is None:
        db.add(
            Member(
                name="홍길동",
                age=28,
                gender="남성",
                region="대구"
            )
        )