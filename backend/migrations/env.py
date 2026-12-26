from alembic import context

from app.database import Base, engine
from app.models.account import Account, Organization, Membership
from app.models.field import Field
from app.models.member_entity import Member
from app.models.revoked_token_entity import RevokedToken

# 1. 회원 및 인증 ORM Model의 metadata 등록

# 2. SQLAlchemy Engine을 이용하여 Database 연결
with engine.connect() as connection:
    context.configure(
        connection=connection,
        target_metadata=Base.metadata,
        render_as_batch=connection.dialect.name == "sqlite",
        compare_type=True
    )

    # 3. Migration 실행
    with context.begin_transaction():
        context.run_migrations()