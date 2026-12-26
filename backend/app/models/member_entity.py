from sqlalchemy import JSON, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Member(Base):
    __tablename__ = "member"
    __table_args__ = {"sqlite_autoincrement": True}

    member_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    org_id: Mapped[int] = mapped_column(
        ForeignKey("organization.id", name="fk_member_org"),
        index=True
    )

    name: Mapped[str] = mapped_column(Text)
    age: Mapped[int] = mapped_column(Integer)
    gender: Mapped[str] = mapped_column(Text)
    region: Mapped[str] = mapped_column(Text)

    email: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # 회원별 사용자 정의 항목 입력값
    extra: Mapped[dict] = mapped_column(JSON, default=dict)

    # 신규 회원의 기본 상태는 활성화
    active: Mapped[bool] = mapped_column(default=True)