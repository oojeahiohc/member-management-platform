import os
from datetime import datetime, timedelta, timezone
from secrets import compare_digest, token_urlsafe

import jwt
from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, Response
from pydantic import BaseModel
from pwdlib import PasswordHash

from app.database import get_db
from app.repositories import revoked_token_repository as repo

# 1. 인증 환경 설정
# database.py에서 backend/.env 환경 변수를 불러옴
router = APIRouter()

secret = os.environ["JWT_SECRET"]
admin_hash = os.environ["ADMIN_HASH"]

# 쉼표로 구분한 허용 Origin 관리
app_origins = {
    origin.strip()
    for origin in os.environ["APP_ORIGIN"].split(",")
    if origin.strip()
}

passwords = PasswordHash.recommended()

COOKIE_NAME = "__Host-access_token"
TOKEN_MINUTES = 15

# Database 연결 의존성 설정
DB = Depends(get_db, scope="function")


# 2. 로그인 요청 Model
class LoginRequest(BaseModel):
    username: str
    password: str


# 3. 인증 실패 및 Origin 검증
def unauthorized():
    return HTTPException(
        status_code=401,
        detail="인증이 필요합니다."
    )


def check_origin(request: Request):
    if request.headers.get("origin") not in app_origins:
        raise HTTPException(
            status_code=403,
            detail="허용되지 않은 요청 출처입니다."
        )


# 4. 로그인 및 JWT 발급
@router.post("/login", dependencies=[Depends(check_origin)])
def login(form: LoginRequest, response: Response):
    # 관리자 아이디 및 비밀번호 검증
    if not passwords.verify(form.password, admin_hash) or form.username != "admin":
        raise unauthorized()

    csrf = token_urlsafe(32)
    expires = datetime.now(timezone.utc) + timedelta(minutes=TOKEN_MINUTES)

    # JWT 생성 및 서명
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

    # 사용자 아이디 및 CSRF Token 반환
    return {
        "username": "admin",
        "csrf_token": csrf
    }


# 5. JWT 및 CSRF 검증
def current_user(
    request: Request,
    token: str | None = Cookie(default=None, alias=COOKIE_NAME),
    db=DB
):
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

    # Repository를 이용하여 JWT 폐기 여부 확인
    if repo.is_revoked(db, data["jti"]):
        raise unauthorized()

    # 데이터 변경 요청에 Origin 및 CSRF 검증 적용
    if request.method not in ("GET", "HEAD", "OPTIONS"):
        check_origin(request)

        csrf = request.headers.get("X-CSRF-Token", "")

        if not compare_digest(csrf.encode(), data["csrf"].encode()):
            raise HTTPException(
                status_code=403,
                detail="CSRF 검증에 실패했습니다."
            )

    return data


# 6. 현재 인증 상태 조회
@router.get("/auth/me")
def me(user: dict = Depends(current_user)):
    return {
        "username": user["sub"],
        "csrf_token": user["csrf"]
    }


# 7. 로그아웃 및 JWT 폐기
@router.post("/logout")
def logout(
    response: Response,
    user: dict = Depends(current_user),
    db=DB
):
    now = int(datetime.now(timezone.utc).timestamp())

    # 만료된 JWT 폐기 정보 삭제
    repo.delete_expired_tokens(db, now)

    # 현재 JWT의 폐기 정보 등록
    repo.revoke_token(db, user["jti"], user["exp"])

    # Transaction은 get_db()에서 처리

    # JWT Cookie 삭제
    response.delete_cookie(
        key=COOKIE_NAME,
        path="/",
        httponly=True,
        secure=True,
        samesite="strict"
    )

    return {"message": "로그아웃되었습니다."}