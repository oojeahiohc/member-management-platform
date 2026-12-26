from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


# 1. 조직 Model
class Organization(Base):
    __tablename__ = "organization"

    id: Mapped[int] = mapped_column(primary_key=True)

    # 조직명 중복 허용
    name: Mapped[str] = mapped_column(String(80))

    # 조직 보관 여부
    archived: Mapped[bool] = mapped_column(default=False)


# 2. 계정 Model
class Account(Base):
    __tablename__ = "account"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(40), unique=True)
    password_hash: Mapped[str]
    active: Mapped[bool] = mapped_column(default=True)


# 3. 조직 소속 Model
class Membership(Base):
    __tablename__ = "membership"

    # account_id와 org_id를 복합 기본 키로 사용
    account_id: Mapped[int] = mapped_column(
        ForeignKey("account.id"),
        primary_key=True
    )

    org_id: Mapped[int] = mapped_column(
        ForeignKey("organization.id"),
        primary_key=True
    )

    # 해당 조직에서의 권한
    role: Mapped[str] = mapped_column(String(12))

    # 조직 초대 수락 여부
    accepted: Mapped[bool] = mapped_column(default=False)