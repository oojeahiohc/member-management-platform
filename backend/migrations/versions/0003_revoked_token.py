from alembic import op
import sqlalchemy as sa

# 1. Revision 정보
revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


# 2. JWT 폐기 Table 생성
def upgrade():
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    # 기존 SQLite 인증 Table이 존재하는 경우 재사용
    if bind.dialect.name == "sqlite" and inspector.has_table("revoked_token"):
        columns = {
            column["name"]: column
            for column in inspector.get_columns("revoked_token")
        }

        # 기존 Table 구조 확인
        if (
            set(columns) != {"jti", "expires_at"}
            or inspector.get_pk_constraint("revoked_token")["constrained_columns"] != ["jti"]
            or columns["expires_at"]["nullable"]
        ):
            raise RuntimeError("기존 JWT 폐기 Table 구조를 확인하세요.")

        # 기존 SQLite의 TEXT PRIMARY KEY에 NOT NULL 적용
        if columns["jti"]["nullable"]:
            with op.batch_alter_table("revoked_token") as batch:
                batch.alter_column(
                    "jti",
                    existing_type=sa.Text(),
                    nullable=False
                )

        return

    # 새로운 Database에는 Table 생성
    op.create_table(
        "revoked_token",
        sa.Column("jti", sa.Text(), primary_key=True),
        sa.Column(
            "expires_at",
            sa.BigInteger().with_variant(sa.Integer(), "sqlite"),
            nullable=False
        )
    )


# 3. 폐기 정보 유실 방지를 위해 자동 downgrade 제한
def downgrade():
    raise RuntimeError(
        "JWT 폐기 정보 보호를 위해 이 Revision의 downgrade는 지원하지 않습니다."
    )