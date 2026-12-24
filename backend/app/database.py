from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# 1. 기존 SQLite Database의 절대 경로 지정
DB_PATH = Path(__file__).resolve().parents[1] / "member.db"
DATABASE_URL = "sqlite:///" + DB_PATH.as_posix()

# 2. Database 연결을 관리하는 Engine 생성
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# 3. Session Factory 생성
SessionLocal = sessionmaker(
    bind=engine,
    expire_on_commit=False
)

# 4. ORM Model의 공통 Base 클래스 정의
class Base(DeclarativeBase):
    pass

# 5. Session 및 Transaction 관리
def get_db():
    # 정상 종료 시 commit, 예외 발생 시 rollback 및 Session 종료
    with SessionLocal.begin() as db:
        yield db

# 6. Table 초기화
def init_db():
    # ORM Model을 import하여 Base.metadata에 Table 정보 등록
    from app.models.member_entity import Member

    # 존재하지 않는 Table만 생성
    Base.metadata.create_all(engine)