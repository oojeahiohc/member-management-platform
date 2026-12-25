from alembic import op
import sqlalchemy as sa

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade():
    connection = op.get_bind()

    # 1. 기존 admin의 소속 조직 ID 확인
    org_id = connection.execute(
        sa.text("SELECT org_id FROM account WHERE username = 'admin'")
    ).scalar_one_or_none()

    if org_id is None:
        raise RuntimeError("기존 admin 계정을 먼저 이전하세요.")

    # 2. NULL을 허용하는 조직 ID Column 추가
    op.add_column("member", sa.Column("org_id", sa.Integer))

    # 3. 기존 회원을 기본 조직에 배정
    connection.execute(
        sa.text("UPDATE member SET org_id = :org_id"),
        {"org_id": org_id}
    )

    # 4. NOT NULL 및 Foreign Key 적용
    op.alter_column("member", "org_id", nullable=False)

    op.create_foreign_key(
        "fk_member_org",
        "member",
        "organization",
        ["org_id"],
        ["id"]
    )

    # 5. 조직별 조회를 위한 Index 생성
    op.create_index("ix_member_org_id", "member", ["org_id"])


def downgrade():
    raise RuntimeError("소속 정보 보존을 위해 백업 복원 절차를 사용하세요.")