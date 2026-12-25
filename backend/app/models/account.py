from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


# 1. 조직 Model
class Organization(Base):
    __tablename__ = "organization"

    id: Mapped[int] = mapped_column(primary_key=True)

    # 동일한 조직명 허용
    name: Mapped[str] = mapped_column(String(80))


# 2. 계정 Model
class Account(Base):
    __tablename__ = "account"

    id: Mapped[int] = mapped_column(primary_key=True)

    # 전체 조직에서 중복되지 않는 로그인 아이디
    username: Mapped[str] = mapped_column(String(40), unique=True)

    password_hash: Mapped[str]

    # 소속 조직의 Primary Key 참조
    org_id: Mapped[int] = mapped_column(ForeignKey("organization.id"))

    role: Mapped[str] = mapped_column(String(12))

    # 신규 계정의 기본 상태는 활성화
    active: Mapped[bool] = mapped_column(default=True)