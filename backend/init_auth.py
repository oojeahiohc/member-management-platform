from getpass import getpass
from secrets import token_urlsafe
from pwdlib import PasswordHash

# 1. 관리자 비밀번호 입력 및 검증
password = getpass("관리자 비밀번호: ")

if len(password) < 5:
    raise SystemExit("5자 이상 입력하세요.")

# 2. 비밀번호 해시 생성
digest = PasswordHash.recommended().hash(password)

# 3. JWT 비밀 키 및 환경 변수 파일 생성
# x 모드: 기존 파일을 덮어쓰지 않고 새 파일 생성
with open(".env", "x", encoding="utf-8") as env:
    env.write(
        f"JWT_SECRET={token_urlsafe(48)}\n"
        f"ADMIN_HASH={digest}\n"
        "APP_ORIGIN=http://localhost:5173\n"
    )
