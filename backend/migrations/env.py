from alembic import context

from app.database import Base, engine
from app.models.member_entity import Member

# 1. 기존 인증용 Table을 자동 비교 대상에서 제외
def include_name(name, type_, parent_names):
    if type_ == "table" and name == "revoked_token":
        return False

    return True

# 2. SQLAlchemy Engine을 이용하여 Database 연결
with engine.connect() as connection:
    context.configure(
        connection=connection,
        target_metadata=Base.metadata, # 비교할 ORM Model 정보
        include_name=include_name,     # 인증 Table 제외
        render_as_batch=connection.dialect.name == "sqlite",
        compare_type=True             # Column 타입 비교
    )

    # 3. Migration 실행
    with context.begin_transaction():
        context.run_migrations()