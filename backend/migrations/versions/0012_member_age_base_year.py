from datetime import datetime, timedelta, timezone

from alembic import op
import sqlalchemy as sa

from migrations.member_batch import alter_member


revision = "0012"
down_revision = "0011"


def upgrade():
    year = datetime.now(timezone(timedelta(hours=9))).year
    op.add_column("member", sa.Column("age_base_year", sa.Integer(), nullable=True))

    # 기존 나이는 마지막 입력 연도가 없으므로 마이그레이션 연도를 기준으로 유지
    member = sa.table("member", sa.column("age_base_year", sa.Integer()))
    op.execute(member.update().values(age_base_year=year))

    with alter_member() as batch:
        batch.alter_column("age_base_year", existing_type=sa.Integer(), nullable=False)


def downgrade():
    year = datetime.now(timezone(timedelta(hours=9))).year
    member = sa.table("member", sa.column("age", sa.Integer()), sa.column("age_base_year", sa.Integer()))
    op.execute(member.update().values(age=member.c.age + year - member.c.age_base_year))

    with alter_member() as batch:
        batch.drop_column("age_base_year")
