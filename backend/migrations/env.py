from alembic import context

from app.database import Base, engine
from app.models.account import Account, Organization, Membership
from app.models.field import Field
from app.models.member_entity import Member
from app.models.revoked_token_entity import RevokedToken

# 1. 회원 및 인증 ORM Model의 metadata 등록

# 2. SQLAlchemy Engine을 이용하여 Database 연결
with engine.connect() as connection:
    sqlite = connection.dialect.name == "sqlite"
    context.configure(
        connection=connection,
        target_metadata=Base.metadata,
        render_as_batch=sqlite,
        transactional_ddl=True if sqlite else None,
        compare_type=True
    )

    # 3. Migration 실행
    with context.begin_transaction():
        # SQLite의 DDL도 실패 시 데이터 및 Revision과 함께 되돌립니다.
        if sqlite and not connection.connection.driver_connection.in_transaction:
            connection.exec_driver_sql("BEGIN")

        context.run_migrations()

        if sqlite and connection.exec_driver_sql("PRAGMA foreign_key_check").first():
            raise RuntimeError("SQLite의 외래 키 참조를 확인하세요.")
