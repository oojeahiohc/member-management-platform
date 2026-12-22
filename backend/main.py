from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sqlite3
from fastapi.middleware.cors import CORSMiddleware

# 1. FastAPI Application 생성
app = FastAPI()

# 2. Pydantic Model 정의
# 회원 등록 및 수정 Request Body의 데이터 구조와 타입 정의
class MemberRequest(BaseModel):
    name: str
    age: int
    gender: str
    region: str

# 3. SQLite Database 연결
DB_NAME = "member.db"

def get_connection():
    conn = sqlite3.connect(DB_NAME) # 파일이 없으면 자동 생성
    conn.row_factory = sqlite3.Row  # Column 이름으로 조회 결과에 접근
    return conn


# 4. 회원 Table 생성
def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    # Table이 존재하지 않는 경우에만 생성
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS member (
            member_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            gender TEXT NOT NULL,
            region TEXT NOT NULL
        )
    """)

    conn.commit()  # 변경 사항 확정
    conn.close()   # Database 연결 종료


# 5. Application 초기화
# main.py가 실행 또는 import될 때 회원 Table 초기화
init_db()

# 6. CORS Middleware 등록
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vue 개발 서버 Origin 허용
    allow_credentials=True,  # 쿠키 등 인증 정보 허용
    allow_methods=["*"],     # 모든 HTTP Method 허용
    allow_headers=["*"],     # 모든 Request Header 허용
)


# 7. 회원 목록 조회 API
@app.get("/members")
def get_members():
    conn = get_connection()
    cursor = conn.cursor()

    # 회원 번호 기준 오름차순 조회
    cursor.execute("""
        SELECT member_id, name, age, gender, region
        FROM member
        ORDER BY member_id
    """)

    rows = cursor.fetchall()
    conn.close()

    # 각 Row를 Dictionary로 변환하여 List 반환
    return [dict(row) for row in rows]


# 8. 회원 상세 조회 API
@app.get("/members/{member_id}")
def get_member(member_id: int):
    conn = get_connection()
    cursor = conn.cursor()

    # Path Parameter로 전달받은 회원 번호를 이용하여 조회
    cursor.execute("""
        SELECT member_id, name, age, gender, region
        FROM member
        WHERE member_id = ?
    """, (member_id,))

    row = cursor.fetchone()
    conn.close()

    # 회원이 존재하지 않으면 404 Response 반환
    if row is None:
        raise HTTPException(status_code=404, detail="회원을 찾을 수 없습니다.")

    return dict(row)


# 9. 회원 등록 API
# 등록 성공 시 201 Created 반환
@app.post("/members", status_code=201)
def create_member(member: MemberRequest):
    conn = get_connection()
    cursor = conn.cursor()

    # Request Body의 회원 정보를 Placeholder로 전달하여 등록
    cursor.execute("""
        INSERT INTO member (name, age, gender, region)
        VALUES (?, ?, ?, ?)
    """, (member.name, member.age, member.gender, member.region))

    conn.commit()

    # Database에서 자동 생성된 회원 번호 가져오기
    member_id = cursor.lastrowid
    conn.close()

    # 등록된 회원 정보 반환
    return {
        "member_id": member_id,
        "name": member.name,
        "age": member.age,
        "gender": member.gender,
        "region": member.region
    }


# 10. 회원 수정 API
@app.put("/members/{member_id}")
def update_member(member_id: int, member: MemberRequest):
    conn = get_connection()
    cursor = conn.cursor()

    # Path Parameter로 수정 대상을 지정하고 Request Body의 정보로 교체
    cursor.execute("""
        UPDATE member
        SET name = ?, age = ?, gender = ?, region = ?
        WHERE member_id = ?
    """, (member.name, member.age, member.gender, member.region, member_id))

    conn.commit()

    # 수정된 Row가 없으면 404 Response 반환
    if cursor.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="회원을 찾을 수 없습니다.")

    conn.close()

    return {"message": "수정되었습니다."}

# 11. 회원 삭제 API
@app.delete("/members/{member_id}")
def delete_member(member_id: int):
    conn = get_connection()
    cursor = conn.cursor()

    # Path Parameter로 전달받은 회원 번호에 해당하는 Row 삭제
    cursor.execute("""
        DELETE FROM member
        WHERE member_id = ?
    """, (member_id,))

    conn.commit()

    # 삭제된 Row가 없으면 404 Response 반환
    if cursor.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="회원을 찾을 수 없습니다.")

    conn.close()

    return {"message": "삭제되었습니다."}