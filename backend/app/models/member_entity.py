from sqlalchemy import Integer, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base

# 회원 ORM Model 정의
class Member(Base):
    # 기존 SQLite의 member Table과 연결
    __tablename__ = "member"

    # 기존 AUTOINCREMENT 설정 유지
    __table_args__ = {"sqlite_autoincrement": True}

    # 기존 Table과 동일한 Column 및 타입 정의
    member_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    age: Mapped[int] = mapped_column(Integer)
    gender: Mapped[str] = mapped_column(Text)
    region: Mapped[str] = mapped_column(Text)