from sqlalchemy import delete
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert

from app.models.revoked_token_entity import RevokedToken

# 1. JWT 폐기 여부 조회
def is_revoked(db, jti):
    return db.get(RevokedToken, jti) is not None


# 2. JWT 폐기 정보 등록
def revoke_token(db, jti, expires_at):
    # Database에 맞는 INSERT 함수 선택
    insert = (
        pg_insert
        if db.get_bind().dialect.name == "postgresql"
        else sqlite_insert
    )

    stmt = insert(RevokedToken).values(
        jti=jti,
        expires_at=expires_at
    )

    # 동일한 jti가 존재하면 INSERT 생략
    db.execute(
        stmt.on_conflict_do_nothing(index_elements=[RevokedToken.jti])
    )


# 3. 만료된 JWT 폐기 정보 삭제
def delete_expired_tokens(db, now):
    db.execute(
        delete(RevokedToken).where(
            RevokedToken.expires_at <= now
        )
    )