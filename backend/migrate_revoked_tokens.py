import sqlite3
from contextlib import closing
from datetime import datetime, timezone

from app.database import DB_PATH, engine, SessionLocal
from app.models.revoked_token_entity import RevokedToken
from app.repositories import revoked_token_repository as repo

# 1. 이전 대상 Database 확인
if engine.dialect.name != "postgresql" or engine.url.database != "member_dev":
    raise SystemExit("개발용 PostgreSQL Database에 연결하세요.")

now = int(datetime.now(timezone.utc).timestamp())

# 2. 기존 SQLite에서 만료되지 않은 폐기 정보 조회
with closing(
    sqlite3.connect(DB_PATH.as_uri() + "?mode=ro", uri=True)
) as source:
    rows = source.execute(
        """
        SELECT jti, expires_at
        FROM revoked_token
        WHERE expires_at > ?
        """,
        (now,)
    ).fetchall()

# 3. PostgreSQL에 폐기 정보 등록 및 확인
with SessionLocal.begin() as db:
    for jti, expires_at in rows:
        repo.revoke_token(db, jti, expires_at)

        # 기존 폐기 정보가 정상적으로 유지되는지 확인
        saved = db.get(RevokedToken, jti)

        if saved is None or saved.expires_at < expires_at:
            raise RuntimeError("JWT 폐기 정보 이전에 실패했습니다.")

print(f"유효한 JWT 폐기 정보 {len(rows)}건 이전 완료")