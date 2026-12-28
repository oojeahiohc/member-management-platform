from alembic import op
import sqlalchemy as sa


revision = "0009"
down_revision = "0008"


def upgrade():
    # 1. 기존 행을 보존하면서 통계 설정 Column 추가
    op.add_column(
        "custom_field",
        sa.Column("statistics", sa.JSON(), nullable=False, server_default=sa.text("'[]'"))
    )

    # 2. 기존 항목은 27단계의 자료형별 통계 설정을 유지
    fields = sa.table(
        "custom_field",
        sa.column("kind", sa.String(12)),
        sa.column("statistics", sa.JSON())
    )

    connection = op.get_bind()

    connection.execute(
        fields.update().where(fields.c.kind.in_(["integer", "decimal"]))
        .values(statistics=["count", "sum", "average"])
    )

    connection.execute(
        fields.update().where(fields.c.kind == "choice")
        .values(statistics=["count", "distribution"])
    )

    connection.execute(
        fields.update().where(fields.c.kind.in_(["text", "date"]))
        .values(statistics=["count"])
    )

    # 3. 이후 신규 항목의 초기값은 ORM에서 관리
    with op.batch_alter_table("custom_field") as batch:
        batch.alter_column("statistics", server_default=None)


def downgrade():
    raise RuntimeError("통계 설정을 보존하려면 백업을 사용하세요.")
