from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base

class Member(Base):
    __tablename__ = "member"
    __table_args__ = {"sqlite_autoincrement": True}

    member_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    # 회원의 소속 조직 ID
    org_id: Mapped[int] = mapped_column(
        ForeignKey("organization.id", name="fk_member_org"),
        index=True
    )
    name: Mapped[str] = mapped_column(Text)
    age: Mapped[int] = mapped_column(Integer)
    gender: Mapped[str] = mapped_column(Text)
    region: Mapped[str] = mapped_column(Text)

    # 기존 회원 데이터를 유지하기 위해 NULL을 허용하는 email 추가
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)