import os
import hmac
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from secrets import compare_digest, token_urlsafe

import jwt
from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, Response
from pydantic import BaseModel
from pwdlib import PasswordHash
from sqlalchemy import select

from app.database import get_db
from app.models.account import Account, Organization
from app.repositories import revoked_token_repository as repo


# 1. 인증 환경 설정
router = APIRouter()

secret = os.environ["JWT_SECRET"]

app_origins = {
    origin.strip()
    for origin in os.environ["APP_ORIGIN"].split(",")
    if origin.strip()
}

passwords = PasswordHash.recommended()

COOKIE_NAME = "__Host-access_token"
TOKEN_MINUTES = 15

DB = Depends(get_db, scope="function")


# 2. 로그인 요청 Model
class LoginRequest(BaseModel):
    username: str
    password: str


# 3. 인증된 계정 및 JWT 정보
@dataclass(frozen=True)
class AuthContext:
    account_id: int
    username: str
    org_id: int
    role: str
    jti: str
    csrf: str
    exp: int


# 4. 인증 실패 및 Origin 검증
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


# 5. 비밀번호 변경 여부 검증용 값 생성
def token_version(password_hash):
    return hmac.digest(
        secret.encode(),
        password_hash.encode(),
        "sha256"
    ).hex()


# 6. 인증 상태 응답 생성
def user_response(user, csrf, db):
    org = db.get(Organization, user.org_id)

    return {
        "username": user.username,
        "org_id": user.org_id,
        "organization": org.name,
        "role": user.role,
        "csrf_token": csrf
    }


# 7. Database 기반 로그인 및 JWT 발급
@router.post("/login", dependencies=[Depends(check_origin)])
def login(form: LoginRequest, response: Response, db=DB):
    name = form.username.strip().lower()

    # 로그인 계정 조회
    user = db.scalar(
        select(Account).where(Account.username == name)
    )

    # 계정 존재 여부, 활성화 상태 및 비밀번호 검증
    if (
        not user
        or not user.active
        or not passwords.verify(form.password, user.password_hash)
    ):
        raise unauthorized()

    csrf = token_urlsafe(32)
    expires = datetime.now(timezone.utc) + timedelta(minutes=TOKEN_MINUTES)

    token = jwt.encode(
        {
            "sub": str(user.id),
            "exp": expires,
            "jti": token_urlsafe(32),
            "csrf": csrf,
            "ver": token_version(user.password_hash)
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

    return user_response(user, csrf, db)


# 8. JWT 및 CSRF 검증
def current_user(
    request: Request,
    token: str | None = Cookie(default=None, alias=COOKIE_NAME),
    db=DB
):
    if not token:
        raise unauthorized()

    try:
        data = jwt.decode(
            token,
            secret,
            algorithms=["HS256"],
            options={"require": ["sub", "exp", "jti", "csrf", "ver"]}
        )

        account_id = int(data["sub"])
        expires_at = int(data["exp"])

        if not all(
            isinstance(data[key], str)
            for key in ("jti", "csrf", "ver")
        ):
            raise ValueError()

    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise unauthorized()

    # JWT 폐기 여부 확인
    if repo.is_revoked(db, data["jti"]):
        raise unauthorized()

    # 현재 계정의 활성화 상태 확인
    user = db.get(Account, account_id)

    if not user or not user.active:
        raise unauthorized()

    # 비밀번호 변경 시 이전 JWT 무효화
    if not compare_digest(
        data["ver"].encode(),
        token_version(user.password_hash).encode()
    ):
        raise unauthorized()

    # 데이터 변경 요청의 Origin 및 CSRF 검증
    if request.method not in ("GET", "HEAD", "OPTIONS"):
        check_origin(request)

        csrf = request.headers.get("X-CSRF-Token", "")

        if not compare_digest(csrf.encode(), data["csrf"].encode()):
            raise HTTPException(
                status_code=403,
                detail="CSRF 검증에 실패했습니다."
            )

    # 로그인 계정의 현재 조직 및 권한 반환
    return AuthContext(
        account_id=user.id,
        username=user.username,
        org_id=user.org_id,
        role=user.role,
        jti=data["jti"],
        csrf=data["csrf"],
        exp=expires_at
    )


# 9. owner 권한 검증
def owner(user: AuthContext = Depends(current_user)):
    if user.role != "owner":
        raise HTTPException(
            status_code=403,
            detail="관리자 권한이 필요합니다."
        )

    return user


# 10. 현재 인증 상태 조회
@router.get("/auth/me")
def me(user: AuthContext = Depends(current_user), db=DB):
    return user_response(user, user.csrf, db)


# 11. 로그아웃 및 JWT 폐기
@router.post("/logout")
def logout(
    response: Response,
    user: AuthContext = Depends(current_user),
    db=DB
):
    now = int(datetime.now(timezone.utc).timestamp())

    repo.delete_expired_tokens(db, now)
    repo.revoke_token(db, user.jti, user.exp)

    response.delete_cookie(
        key=COOKIE_NAME,
        path="/",
        httponly=True,
        secure=True,
        samesite="strict"
    )

    return {"message": "로그아웃되었습니다."}