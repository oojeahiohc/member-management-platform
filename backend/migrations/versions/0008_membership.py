from alembic import op
import sqlalchemy as sa


revision = "0008"
down_revision = "0007"


def upgrade():
    # 1. 조직 보관 상태 추가
    op.add_column(
        "organization",
        sa.Column(
            "archived",
            sa.Boolean,
            nullable=False,
            server_default=sa.false()
        )
    )

    with op.batch_alter_table("organization") as batch:
        batch.alter_column("archived", server_default=None)

    # 2. 조직 소속 Table 생성
    op.create_table(
        "membership",
        sa.Column(
            "account_id",
            sa.Integer,
            sa.ForeignKey("account.id"),
            primary_key=True
        ),
        sa.Column(
            "org_id",
            sa.Integer,
            sa.ForeignKey("organization.id"),
            primary_key=True
        ),
        sa.Column("role", sa.String(12), nullable=False),
        sa.Column("accepted", sa.Boolean, nullable=False)
    )

    # 3. 기존 계정의 소속 및 권한 이전
    # 기존 소속은 이미 수락된 상태로 저장
    op.execute("""
        INSERT INTO membership (account_id, org_id, role, accepted)
        SELECT id, org_id, role, TRUE
        FROM account
    """)

    # 4. Account의 기존 소속 정보 제거
    with op.batch_alter_table("account") as batch:
        batch.drop_column("org_id")
        batch.drop_column("role")


def downgrade():
    raise RuntimeError("복수 소속 데이터를 보존하려면 변경 전 백업을 복원하세요.")
