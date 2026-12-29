from alembic import op
import sqlalchemy as sa

from migrations.member_batch import alter_member


revision = "0010"
down_revision = "0009"


def upgrade():
    # 1. 기존 회원에게 조직별 번호 부여
    op.add_column("member", sa.Column("member_no", sa.Integer(), nullable=True))

    op.execute("""
        WITH numbered AS (
            SELECT member_id,
                   ROW_NUMBER() OVER (PARTITION BY org_id ORDER BY member_id) AS member_no
            FROM member
        )
        UPDATE member
        SET member_no = numbered.member_no
        FROM numbered
        WHERE member.member_id = numbered.member_id
    """)

    # 2. 조직별 회원 번호의 유일성과 유효한 범위 보장
    with alter_member() as batch:
        batch.alter_column("member_no", existing_type=sa.Integer(), nullable=False)
        batch.create_unique_constraint("uq_member_org_no", ["org_id", "member_no"])
        batch.create_check_constraint("ck_member_no_positive", "member_no > 0")


def downgrade():
    with alter_member() as batch:
        batch.drop_constraint("ck_member_no_positive", type_="check")
        batch.drop_constraint("uq_member_org_no", type_="unique")
        batch.drop_column("member_no")
