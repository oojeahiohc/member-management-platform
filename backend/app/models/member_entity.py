from datetime import date, datetime, timedelta, timezone

from sqlalchemy import JSON, CheckConstraint, Date, ForeignKey, Integer, String, Text, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


def current_age_year():
    return datetime.now(timezone(timedelta(hours=9))).year


class Member(Base):
    __tablename__ = "member"
    __table_args__ = (
        UniqueConstraint("org_id", "member_no", name="uq_member_org_no"),
        CheckConstraint("member_no > 0", name="ck_member_no_positive"),
        {"sqlite_autoincrement": True}
    )

    member_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    org_id: Mapped[int] = mapped_column(
        ForeignKey("organization.id", name="fk_member_org"),
        index=True
    )
    member_no: Mapped[int] = mapped_column(Integer)

    name: Mapped[str] = mapped_column(Text)
    age: Mapped[int] = mapped_column(Integer)
    age_base_year: Mapped[int] = mapped_column(Integer, default=current_age_year)
    gender: Mapped[str] = mapped_column(Text)
    region: Mapped[str] = mapped_column(Text)
    registered_date: Mapped[date | None] = mapped_column(Date, server_default=func.current_date())

    email: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # 회원별 사용자 정의 항목 입력값
    extra: Mapped[dict] = mapped_column(JSON, default=dict)

    # 신규 회원의 기본 상태는 활성화
    active: Mapped[bool] = mapped_column(default=True)
