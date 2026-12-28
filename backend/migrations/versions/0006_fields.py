from alembic import op
import sqlalchemy as sa

from migrations.member_batch import alter_member

revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None


def upgrade():
    # 1. 사용자 정의 항목 Table 생성
    op.create_table(
        "custom_field",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column(
            "org_id",
            sa.Integer,
            sa.ForeignKey("organization.id"),
            nullable=False
        ),
        sa.Column("label", sa.String(50), nullable=False),
        sa.Column("kind", sa.String(12), nullable=False),
        sa.Column("options", sa.JSON, nullable=False),
        sa.Column("required", sa.Boolean, nullable=False),
        sa.Column("visible", sa.Boolean, nullable=False),
        sa.Column("position", sa.Integer, nullable=False),
        sa.Column("archived", sa.Boolean, nullable=False),
        sa.UniqueConstraint("org_id", "label", name="uq_org_label")
    )

    # 2. 기존 회원에게 빈 JSON 객체 지정
    op.add_column(
        "member",
        sa.Column(
            "extra",
            sa.JSON,
            nullable=False,
            server_default="{}"
        )
    )

    # 3. Database 기본값 제거
    with alter_member() as batch:
        batch.alter_column("extra", server_default=None)


def downgrade():
    raise RuntimeError("사용자 정의 값을 보존하려면 백업을 사용하세요.")
