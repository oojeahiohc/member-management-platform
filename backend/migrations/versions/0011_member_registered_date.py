from alembic import op
import sqlalchemy as sa

from migrations.member_batch import alter_member


revision = "0011"
down_revision = "0010"


def upgrade():
    # 기존 회원은 등록일 정보가 없으므로 NULL로 유지
    op.add_column("member", sa.Column("registered_date", sa.Date(), nullable=True))

    # 신규 회원은 Database의 현재 날짜로 등록일 자동 저장
    with alter_member() as batch:
        batch.alter_column("registered_date", existing_type=sa.Date(), server_default=sa.text("CURRENT_DATE"))


def downgrade():
    with alter_member() as batch:
        batch.drop_column("registered_date")
