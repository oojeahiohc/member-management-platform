from alembic import op
import sqlalchemy as sa

# 1. 최초 Revision 정의
revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

# 2. 기존 회원 Table과 동일한 구조 생성
def upgrade():
    op.create_table(
        "member",
        sa.Column("member_id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("age", sa.Integer(), nullable=False),
        sa.Column("gender", sa.Text(), nullable=False),
        sa.Column("region", sa.Text(), nullable=False),
        sqlite_autoincrement=True
    )

# 3. 최초 Revision을 되돌리는 경우 Table 삭제
def downgrade():
    op.drop_table("member")