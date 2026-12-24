import sqlite3
from pathlib import Path

# 1. 기존 backend/member.db 파일의 절대 경로 지정
DB_NAME = Path(__file__).resolve().parents[1] / "member.db"

# 2. Database 연결 및 Transaction 관리
def get_db():
    # SQLite 연결을 다른 스레드에서도 사용할 수 있도록 설정
    db = sqlite3.connect(DB_NAME, check_same_thread=False)
    db.row_factory = sqlite3.Row # Column Name으로 조회 결과에 접근

    try:
        yield db       # Database 연결 객체 제공
        db.commit()    # 변경 사항 저장
    except Exception:
        db.rollback()  # 변경 사항 취소
        raise
    finally:
        db.close()     # 연결 종료

# 3. 회원 Table 생성
def init_db():
    db = sqlite3.connect(DB_NAME)

    try:
        db.execute("""
            CREATE TABLE IF NOT EXISTS member (
                member_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                age INTEGER NOT NULL,
                gender TEXT NOT NULL,
                region TEXT NOT NULL
            )
        """)

        db.commit()
    finally:
        db.close()