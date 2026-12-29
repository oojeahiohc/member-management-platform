import argparse

from sqlalchemy import select

from app.database import engine, SessionLocal
from app.models.account import Organization
from app.models.field import Field
from app.models.member import MemberRequest
from app.models.member_entity import Member
from app.repositories import member_repository as repo


# 1. 개발용 Database 확인
if (
    engine.dialect.name != "postgresql"
    or engine.url.database != "member_dev"
):
    raise SystemExit("개발용 PostgreSQL Database에 연결하세요.")


# 2. 대상 조직 ID 입력
parser = argparse.ArgumentParser()

parser.add_argument("--org-id", type=int, required=True)

args = parser.parse_args()


with SessionLocal.begin() as db:
    # 3. 사용 가능한 조직인지 확인
    org = db.get(Organization, args.org_id)

    if org is None or org.archived:
        raise SystemExit("사용 가능한 조직을 확인하세요.")

    # 4. 필수 사용자 정의 항목 확인
    required_field = db.scalar(
        select(Field.id)
        .where(
            Field.org_id == org.id,
            Field.required.is_(True),
            Field.archived.is_(False)
        )
        .limit(1)
    )

    if required_field is not None:
        raise SystemExit("회원 등록 API를 사용하세요.")

    # 5. 회원이 없는 조직에만 초기 데이터 등록
    if db.scalar(
        select(Member.member_id)
        .where(Member.org_id == org.id)
        .limit(1)
    ) is None:
        repo.create(db, org.id, MemberRequest(
            name="홍길동",
            age=28,
            gender="남성",
            region="대구"
        ))
