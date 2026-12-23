import os
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta, timezone
from secrets import compare_digest, token_urlsafe

import jwt
from dotenv import load_dotenv
from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, Response
from pydantic import BaseModel
from pwdlib import PasswordHash

# 1. 인증 환경 설정
load_dotenv()

router = APIRouter()

secret = os.environ["JWT_SECRET"]       # JWT 서명 및 검증에 사용할 비밀 키
admin_hash = os.environ["ADMIN_HASH"]   # 관리자 비밀번호 해시
app_origin = os.environ["APP_ORIGIN"]   # 허용된 요청 출처

passwords = PasswordHash.recommended()

COOKIE_NAME = "__Host-access_token" # JWT Cookie 이름
TOKEN_MINUTES = 15  # JWT 유효 시간(분)
DB_NAME = "member.db"


class LoginRequest(BaseModel):
    username: str
    password: str


# 2. JWT 폐기 Table 생성
def init_auth_db():
    # closing(): with Block 종료 시 DB 연결의 close() 호출
    with closing(sqlite3.connect(DB_NAME)) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS revoked_token (
                jti TEXT PRIMARY KEY,
                expires_at INTEGER NOT NULL
            )
        """)

        conn.commit()


# 3. 인증 실패 및 Origin 검증
def unauthorized():
    # 공통 401 오류 생성
    return HTTPException(
        status_code=401,
        detail="인증이 필요합니다."
    )


def check_origin(request: Request):
    # 요청의 Origin이 설정한 Frontend Origin과 일치하는지 확인
    if request.headers.get("origin") != app_origin:
        raise HTTPException(
            status_code=403,
            detail="허용되지 않은 요청 출처입니다."
        )


# 4. 로그인 및 JWT 발급
@router.post("/login", dependencies=[Depends(check_origin)])
def login(form: LoginRequest, response: Response):
    # 관리자 아이디 및 비밀번호 해시 검증
    if not passwords.verify(form.password, admin_hash) or form.username != "admin":
        raise unauthorized()

    # CSRF Token 및 만료 시간 생성
    csrf = token_urlsafe(32) # 예측하기 어려운 무작위 문자열 생성
    expires = datetime.now(timezone.utc) + timedelta(minutes=TOKEN_MINUTES)

    # 사용자 식별자, 만료 시간, 고유 식별자 및 CSRF Token에 서명
    token = jwt.encode(
        {
            "sub": "admin",
            "exp": expires,
            "jti": token_urlsafe(32),
            "csrf": csrf
        },
        secret,
        algorithm="HS256"
    )

    # JWT를 HttpOnly Cookie에 저장
    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        max_age=TOKEN_MINUTES * 60,
        path="/",
        httponly=True,
        secure=True,
        samesite="strict"
    )

    # JWT는 JSON Response에 포함하지 않음
    return {
        "username": "admin",
        "csrf_token": csrf
    }


# 5. JWT 및 CSRF 검증
def current_user(
    request: Request,
    token: str | None = Cookie(default=None, alias=COOKIE_NAME)
):
    # Cookie가 없다면 인증 실패
    if not token:
        raise unauthorized()

    try:
        # JWT 서명 및 만료 시간 검증
        data = jwt.decode(
            token,
            secret,
            algorithms=["HS256"],
            options={"require": ["sub", "exp", "jti", "csrf"]}
        )
    except jwt.InvalidTokenError:
        raise unauthorized()

    # 관리자 계정 확인
    if data["sub"] != "admin":
        raise unauthorized()

    # JWT 폐기 여부 확인
    with closing(sqlite3.connect(DB_NAME)) as conn:
        revoked = conn.execute(
            "SELECT 1 FROM revoked_token WHERE jti = ?",
            (data["jti"],)
        ).fetchone()

    if revoked:
        raise unauthorized()

    # 데이터 변경 요청에 Origin 및 CSRF 검증 적용
    if request.method not in ("GET", "HEAD", "OPTIONS"):
        check_origin(request)

        csrf = request.headers.get("X-CSRF-Token", "")

        # compare_digest(): 비교 시간 차이를 이용한 공격 완화
        if not compare_digest(csrf.encode(), data["csrf"].encode()):
            raise HTTPException(
                status_code=403,
                detail="CSRF 검증에 실패했습니다."
            )

    return data


# 6. 현재 인증 상태 조회
@router.get("/auth/me")
def me(user: dict = Depends(current_user)):
    # 새로고침 또는 화면 이동 시 인증 상태 복원에 사용할 정보 반환
    return {
        "username": user["sub"],
        "csrf_token": user["csrf"]
    }


# 7. 로그아웃 및 JWT 폐기
@router.post("/logout")
def logout(response: Response, user: dict = Depends(current_user)):
    now = int(datetime.now(timezone.utc).timestamp())

    with closing(sqlite3.connect(DB_NAME)) as conn:
        # 만료된 JWT 폐기 정보 삭제
        conn.execute(
            "DELETE FROM revoked_token WHERE expires_at <= ?",
            (now,)
        )

        # 현재 JWT의 고유 식별자 저장(동일한 Key가 존재하면 INSERT 생략)
        conn.execute(
            "INSERT OR IGNORE INTO revoked_token (jti, expires_at) VALUES (?, ?)",
            (user["jti"], user["exp"])
        )

        conn.commit()

    # JWT Cookie 삭제
    response.delete_cookie(
        key=COOKIE_NAME,
        path="/",
        httponly=True,
        secure=True,
        samesite="strict"
    )

    return {"message": "로그아웃되었습니다."}