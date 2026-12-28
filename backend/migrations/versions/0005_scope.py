from alembic import op
import sqlalchemy as sa

from migrations.member_batch import alter_member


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

    # 2. 기존 회원 데이터 존재 여부 확인
    has_members = connection.execute(
        sa.text("SELECT EXISTS (SELECT 1 FROM member)")
    ).scalar_one()

    # 기존 회원이 존재할 경우 관리자 이전 필요
    # 신규 Database에는 회원이 없으므로 admin 없이 진행
    if org_id is None and has_members:
        raise RuntimeError("기존 admin 계정을 먼저 이전하세요.")

    # 3. NULL을 허용하는 조직 ID Column 추가
    # 이전 SQLite Migration이 ADD COLUMN 직후 중단된 경우 기존 Column 재사용
    partial = connection.dialect.name == "sqlite" and any(
        column["name"] == "org_id" for column in sa.inspect(connection).get_columns("member")
    )
    if not partial:
        op.add_column("member", sa.Column("org_id", sa.Integer))

    # 4. 기존 회원이 존재하는 경우에만 소속 조직 지정
    if has_members:
        connection.execute(
            sa.text("UPDATE member SET org_id = :org_id WHERE org_id IS NULL"),
            {"org_id": org_id}
        )

    # 5. NOT NULL 및 Foreign Key 적용
    with alter_member() as batch:
        batch.alter_column("org_id", existing_type=sa.Integer(), nullable=False)
        batch.create_foreign_key("fk_member_org", "organization", ["org_id"], ["id"])

    # 6. 조직별 조회를 위한 Index 생성
    op.create_index("ix_member_org_id", "member", ["org_id"])


def downgrade():
    raise RuntimeError("소속 정보 보존을 위해 백업 복원 절차를 사용하세요.")
