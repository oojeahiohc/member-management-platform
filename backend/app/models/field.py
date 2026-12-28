from sqlalchemy import ForeignKey, JSON, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Field(Base):
    __tablename__ = "custom_field"

    # 같은 조직에서 항목 이름 중복 방지
    __table_args__ = (
        UniqueConstraint("org_id", "label", name="uq_org_label"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    org_id: Mapped[int] = mapped_column(ForeignKey("organization.id"))

    label: Mapped[str] = mapped_column(String(50))
    kind: Mapped[str] = mapped_column(String(12))

    # 선택형 항목의 선택지
    options: Mapped[list[str]] = mapped_column(JSON)

    # 항목 설정
    required: Mapped[bool]
    visible: Mapped[bool]
    position: Mapped[int]

    # 조직별로 선택한 통계 방식
    statistics: Mapped[list[str]] = mapped_column(JSON, default=list)

    archived: Mapped[bool] = mapped_column(default=False)
