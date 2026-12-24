import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# 1. 기존 SQLite 파일 및 환경 변수 설정
DB_PATH = Path(__file__).resolve().parents[1] / "member.db"

load_dotenv(DB_PATH.parent / ".env")

# 2. DATABASE_URL이 없으면 SQLite 사용
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///" + DB_PATH.as_posix()
)

# SQLite를 사용할 때만 스레드 관련 옵션 적용
options = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

# 3. Database Engine 생성
engine = create_engine(
    DATABASE_URL,
    connect_args=options,
    pool_pre_ping=True # Pool에서 연결을 가져올 때 유효성 검사
)

# 4. Session Factory 생성
SessionLocal = sessionmaker(
    bind=engine,
    expire_on_commit=False
)

# 5. ORM Model의 공통 Base 정의
class Base(DeclarativeBase):
    pass

# 6. Session 및 Transaction 관리
def get_db():
    with SessionLocal.begin() as db:
        yield db