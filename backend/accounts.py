import argparse
from getpass import getpass

from pwdlib import PasswordHash
from sqlalchemy import select

from app.database import SessionLocal
from app.models.account import Account


def main():
    # 1. 계정 관리 명령 정의
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "action",
        choices=["reset", "disable", "enable"]
    )

    parser.add_argument("username")

    args = parser.parse_args()

    # 2. 계정 조회
    with SessionLocal.begin() as db:
        user = db.scalar(
            select(Account).where(
                Account.username == args.username.strip().lower()
            )
        )

        if user is None:
            raise SystemExit("계정이 없습니다.")

        # 3. 비밀번호 초기화
        if args.action == "reset":
            password = getpass("새 비밀번호: ")

            if (
                not 15 <= len(password) <= 128
                or password != getpass("다시 입력: ")
            ):
                raise SystemExit("비밀번호를 확인하세요.")

            user.password_hash = PasswordHash.recommended().hash(password)

        # 4. 계정 활성화 상태 변경
        else:
            user.active = args.action == "enable"


if __name__ == "__main__":
    main()