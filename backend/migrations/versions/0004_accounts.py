from alembic import op
import sqlalchemy as sa

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade():
    # 1. 조직 Table 생성(조직명 중복 허용)
    op.create_table(
        "organization",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("name", sa.String(80), nullable=False)
    )

    # 2. 계정 Table 생성
    op.create_table(
        "account",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("username", sa.String(40), unique=True, nullable=False),
        sa.Column("password_hash", sa.String, nullable=False),
        sa.Column(
            "org_id",
            sa.Integer,
            sa.ForeignKey("organization.id"),
            nullable=False
        ),
        sa.Column("role", sa.String(12), nullable=False),
        sa.Column("active", sa.Boolean, nullable=False)
    )

    # 3. 기존 관리자 이전을 위한 기본 조직 생성
    op.execute("INSERT INTO organization (name) VALUES ('기본 조직')")


def downgrade():
    raise RuntimeError("계정 보존을 위해 백업 복원 절차를 사용하세요.")