from alembic import op
import sqlalchemy as sa

from migrations.member_batch import alter_member

revision = "0007"
down_revision = "0006"
branch_labels = None
depends_on = None


def upgrade():
    # 기존 회원을 활성 상태로 설정
    op.add_column(
        "member",
        sa.Column(
            "active",
            sa.Boolean,
            nullable=False,
            server_default=sa.true()
        )
    )

    # 이후 기본값은 ORM에서 관리
    with alter_member() as batch:
        batch.alter_column("active", server_default=None)


def downgrade():
    raise RuntimeError("회원 상태 보존을 위해 백업을 사용하세요.")
