from contextlib import contextmanager

from alembic import op
import sqlalchemy as sa


@contextmanager
def alter_member():
    connection = op.get_bind()
    sequence = None

    # SQLite에서 Table을 다시 만들 때 삭제된 회원의 번호도 재사용하지 않도록 보존
    if connection.dialect.name == "sqlite" and sa.inspect(connection).has_table("sqlite_sequence"):
        sequence = connection.exec_driver_sql(
            "SELECT seq FROM sqlite_sequence WHERE name = 'member'"
        ).scalar()

    with op.batch_alter_table("member", table_kwargs={"sqlite_autoincrement": True}) as batch:
        yield batch

    if sequence is not None:
        connection.exec_driver_sql(
            "UPDATE sqlite_sequence SET seq = max(seq, ?) WHERE name = 'member'",
            (sequence,)
        )
