import os
import hmac
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from secrets import compare_digest, token_urlsafe

import jwt
from fastapi import (
    APIRouter,
    Cookie,
    Depends,
    Header,
    HTTPException,
    Request,
    Response
)
from pydantic import BaseModel, ConfigDict, Field
from pwdlib import PasswordHash
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models.account import Account, Organization, Membership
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


# 2. Request Model
class LoginRequest(BaseModel):
    username: str
    password: str


class Signup(BaseModel):
    model_config = ConfigDict(extra="forbid")

    username: str = Field(pattern=r"^[a-z][a-z0-9_]{2,39}$")
    password: str = Field(min_length=15, max_length=128)


class PasswordChange(BaseModel):
    current: str
    new: str = Field(min_length=15, max_length=128)


class SpaceName(BaseModel):
    name: str = Field(min_length=1, max_length=80)


# 3. 인증된 계정 및 JWT 정보
# 조직 ID와 권한은 Membership에서 별도로 조회
@dataclass(frozen=True)
class AuthContext:
    account_id: int
    username: str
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


# 6. 중복 데이터 저장 검증
def save_unique(db):
    try:
        db.flush()
    except IntegrityError as exc:
        # PostgreSQL의 Unique 제약 조건 위반
        if getattr(exc.orig, "sqlstate", None) == "23505":
            raise HTTPException(
                status_code=409,
                detail="이미 사용 중인 아이디 또는 등록된 소속입니다."
            ) from exc

        raise


# 7. 회원가입
@router.post(
    "/signup",
    status_code=201,
    dependencies=[Depends(check_origin)]
)
def signup(body: Signup, db=DB):
    if body.username == "admin":
        raise HTTPException(409, "예약된 아이디입니다.")

    # Account만 생성하고 Membership은 생성하지 않음
    user = Account(
        username=body.username,
        password_hash=passwords.hash(body.password)
    )

    db.add(user)
    save_unique(db)

    return {"username": user.username}


# 8. 로그인 및 JWT 발급
@router.post("/login", dependencies=[Depends(check_origin)])
def login(form: LoginRequest, response: Response, db=DB):
    name = form.username.strip().lower()

    user = db.scalar(
        select(Account).where(Account.username == name)
    )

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

    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        max_age=TOKEN_MINUTES * 60,
        path="/",
        httponly=True,
        secure=True,
        samesite="strict"
    )

    # 로그인 시 조직을 선택하지 않음
    return {
        "username": user.username,
        "csrf_token": csrf
    }


# 9. 계정 인증 및 CSRF 검증
def account(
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
            options={
                "require": ["sub", "exp", "jti", "csrf", "ver"]
            }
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

    # JWT 폐기 여부 검사
    if repo.is_revoked(db, data["jti"]):
        raise unauthorized()

    # 계정 존재 여부와 활성화 상태 검사
    user = db.get(Account, account_id)

    if not user or not user.active:
        raise unauthorized()

    # 비밀번호가 변경된 경우 이전 JWT 차단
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

    return AuthContext(
        account_id=user.id,
        username=user.username,
        jti=data["jti"],
        csrf=data["csrf"],
        exp=expires_at
    )


# 10. 조직 접근 권한 검증
def current_user(
    x_organization: int | None = Header(
        default=None,
        alias="X-Organization"
    ),
    user: AuthContext = Depends(account),
    db=DB
):
    if x_organization is None:
        raise HTTPException(403, "조직을 선택하세요.")

    # 복합 기본 키를 이용하여 소속 조회
    membership = db.get(
        Membership,
        (user.account_id, x_organization)
    )

    org = db.get(Organization, x_organization)

    # 소속 여부, 초대 수락 여부 및 조직 보관 상태 검증
    if (
        membership is None
        or not membership.accepted
        or org is None
        or org.archived
    ):
        raise HTTPException(403, "조직에 접근할 수 없습니다.")

    return membership


# 11. 조직 관리자 권한 검증
def owner(membership: Membership = Depends(current_user)):
    if membership.role != "owner":
        raise HTTPException(403, "관리자 권한이 필요합니다.")

    return membership


# 12. 현재 로그인 상태 조회
@router.get("/auth/me")
def auth_me(user: AuthContext = Depends(account)):
    return {
        "username": user.username,
        "csrf_token": user.csrf
    }


# 13. 현재 JWT 폐기 및 Cookie 제거
def end_session(response, user, db):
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


# 14. 로그아웃
# 조직 선택 여부와 관계없이 로그아웃 가능
@router.post("/logout")
def logout(
    response: Response,
    user: AuthContext = Depends(account),
    db=DB
):
    end_session(response, user, db)

    return {"message": "로그아웃되었습니다."}


# 15. 비밀번호 변경
@router.put("/password")
def change_password(
    body: PasswordChange,
    response: Response,
    user: AuthContext = Depends(account),
    db=DB
):
    target = db.get(Account, user.account_id)

    if not passwords.verify(body.current, target.password_hash):
        raise HTTPException(400, "현재 비밀번호를 확인하세요.")

    target.password_hash = passwords.hash(body.new)

    # 현재 JWT 폐기 및 Cookie 제거
    # 다른 기존 JWT도 비밀번호 검증용 값이 변경되어 사용할 수 없음
    end_session(response, user, db)

    return {"message": "다시 로그인하세요."}


# 16. 내 조직 및 초대 목록 조회
def list_spaces(db, account_id, *, archived=False):
    stmt = (
        select(Organization, Membership)
        .join(Membership, Organization.id == Membership.org_id)
        .where(
            Membership.account_id == account_id,
            Organization.archived.is_(archived)
        )
        .order_by(Organization.id)
    )

    # 보관된 조직은 초대를 수락한 구성원에게만 표시
    if archived:
        stmt = stmt.where(Membership.accepted.is_(True))

    return [
        {
            "id": org.id,
            "name": org.name,
            "role": membership.role,
            "accepted": membership.accepted
        }
        for org, membership in db.execute(stmt)
    ]


@router.get("/spaces")
def spaces(user: AuthContext = Depends(account), db=DB):
    return list_spaces(db, user.account_id)


# 16-1. 내 보관된 조직 목록 조회
@router.get("/spaces/archived")
def archived_spaces(user: AuthContext = Depends(account), db=DB):
    return list_spaces(db, user.account_id, archived=True)


# 17. 조직명 검증
def clean_name(body):
    name = body.name.strip()

    if not name:
        raise HTTPException(422, "조직명을 입력하세요.")

    return name


# 18. 조직 생성
@router.post("/spaces", status_code=201)
def create_space(
    body: SpaceName,
    user: AuthContext = Depends(account),
    db=DB
):
    org = Organization(name=clean_name(body))

    db.add(org)

    # 생성한 조직 ID를 사용하기 위해 flush 실행
    db.flush()

    # 조직 생성자를 해당 조직의 owner로 등록
    db.add(Membership(
        account_id=user.account_id,
        org_id=org.id,
        role="owner",
        accepted=True
    ))

    return {
        "id": org.id,
        "name": org.name
    }


# 19. 선택한 조직 정보 조회
@router.get("/me")
def me(
    membership: Membership = Depends(current_user),
    user: AuthContext = Depends(account),
    db=DB
):
    org = db.get(Organization, membership.org_id)

    return {
        "username": user.username,
        "org_id": org.id,
        "organization": org.name,
        "role": membership.role
    }


# 20. 조직명 변경
@router.put("/space")
def rename(
    body: SpaceName,
    membership: Membership = Depends(owner),
    db=DB
):
    org = db.get(Organization, membership.org_id)

    org.name = clean_name(body)

    return {"name": org.name}


# 21. 조직 보관
@router.delete("/space")
def archive(
    membership: Membership = Depends(owner),
    db=DB
):
    org = db.get(Organization, membership.org_id)

    # 조직 및 소속된 데이터의 물리적 삭제 방지
    org.archived = True

    return {"archived": True}


# 21-1. 조직 복원
@router.patch("/spaces/{org_id}/restore")
def restore_space(
    org_id: int,
    user: AuthContext = Depends(account),
    db=DB
):
    # 보관된 조직은 입장할 수 없으므로 계정과 대상 조직의 소속으로 권한 검증
    membership = db.get(Membership, (user.account_id, org_id))
    org = db.get(Organization, org_id)

    if not membership or not org:
        raise HTTPException(404, "조직을 찾을 수 없습니다.")

    if not membership.accepted or membership.role != "owner":
        raise HTTPException(403, "관리자 권한이 필요합니다.")

    # 기존 조직 ID 및 소속 데이터 유지
    org.archived = False

    return {"archived": False}


# 22. 조직 직원 및 초대 목록 조회
@router.get("/staff")
def staff(
    membership: Membership = Depends(owner),
    db=DB
):
    stmt = (
        select(Account, Membership)
        .join(Membership, Account.id == Membership.account_id)
        .where(
            Membership.org_id == membership.org_id,
            Membership.role == "viewer"
        )
        .order_by(Account.id)
    )

    return [
        {
            "id": user.id,
            "username": user.username,
            "accepted": link.accepted
        }
        for user, link in db.execute(stmt)
    ]


# 23. 조직 직원 초대
@router.post("/staff", status_code=201)
def invite(
    username: str,
    membership: Membership = Depends(owner),
    db=DB
):
    target = db.scalar(
        select(Account).where(
            Account.username == username.strip().lower()
        )
    )

    if not target or not target.active:
        raise HTTPException(404, "가입한 사용자를 확인하세요.")

    # 초대 수락 전까지 조직 접근 차단
    db.add(Membership(
        account_id=target.id,
        org_id=membership.org_id,
        role="viewer",
        accepted=False
    ))

    save_unique(db)

    return {"accepted": False}


# 24. 조직 초대 수락
@router.post("/spaces/{org_id}/accept")
def accept(
    org_id: int,
    user: AuthContext = Depends(account),
    db=DB
):
    membership = db.get(
        Membership,
        (user.account_id, org_id)
    )

    org = db.get(Organization, org_id)

    if not membership or not org or org.archived:
        raise HTTPException(404, "초대가 없습니다.")

    membership.accepted = True

    return {"accepted": True}


# 25. 초대 취소 및 직원 소속 제거
@router.delete("/staff/{account_id}")
def revoke(
    account_id: int,
    membership: Membership = Depends(owner),
    db=DB
):
    target = db.get(
        Membership,
        (account_id, membership.org_id)
    )

    # owner는 직원 제거 대상에서 제외
    if not target or target.role != "viewer":
        raise HTTPException(404, "직원을 찾을 수 없습니다.")

    # Account가 아닌 조직 소속 정보만 삭제
    db.delete(target)

    return {"removed": True}
