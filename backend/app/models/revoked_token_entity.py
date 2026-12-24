from sqlalchemy import BigInteger, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base

# JWT 폐기 정보 ORM Model
class RevokedToken(Base):
    __tablename__ = "revoked_token"

    # JWT 고유 식별자
    jti: Mapped[str] = mapped_column(Text, primary_key=True)

    # JWT 만료 시각(Unix Timestamp)
    expires_at: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer(), "sqlite")
    )