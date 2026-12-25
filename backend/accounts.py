import argparse
import os
import re
from getpass import getpass

from pwdlib import PasswordHash
from sqlalchemy import select

from app.database import SessionLocal
from app.models.account import Account, Organization


# 1. 비밀번호 입력 및 해시 생성
def read_hash():
    password = getpass("비밀번호 5자 이상: ")

    if len(password) < 5 or password != getpass("다시 입력: "):
        raise SystemExit("비밀번호 길이 또는 확인값을 점검하세요.")

    return PasswordHash.recommended().hash(password)


def main():
    # 2. CLI 명령어 및 인자 정의
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "action",
        choices=["bootstrap", "create", "disable", "enable", "reset"]
    )
    parser.add_argument("username", nargs="?")
    parser.add_argument("--role", choices=["owner", "viewer"], default="viewer")

    # 두 옵션을 동시에 사용할 수 없도록 제한
    org_group = parser.add_mutually_exclusive_group()
    org_group.add_argument("--org-id", type=int)
    org_group.add_argument("--new-org")

    args = parser.parse_args()

    name = (
        args.username or ("admin" if args.action == "bootstrap" else "")
    ).strip().lower()

    # 로그인 아이디 형식 검증
    if not re.fullmatch(r"[a-z][a-z0-9_]{2,39}", name):
        parser.error("아이디는 영문자로 시작하는 영문 소문자, 숫자, 밑줄 3~40자")

    # 3. Database Transaction
    with SessionLocal.begin() as db:
        user = db.scalar(
            select(Account).where(Account.username == name)
        )

        # 4. 기존 계정 관리
        if args.action in ("disable", "enable", "reset"):
            if not user or args.org_id is None:
                parser.error("기존 아이디와 --org-id가 필요합니다.")

            if user.org_id != args.org_id:
                parser.error("소속 조직이 일치하지 않습니다.")

            if args.action == "reset":
                user.password_hash = read_hash()
            else:
                user.active = args.action == "enable"

            return

        # 5. 중복 계정 생성 방지
        if user:
            parser.error("이미 사용 중인 아이디입니다.")

        # 6. 관리자 이전 및 신규 계정 검증
        if args.action == "bootstrap":
            if name != "admin" or args.org_id is None:
                parser.error("admin 및 기존 조직 ID가 필요합니다.")

            role = "owner"
            digest = os.getenv("ADMIN_HASH")

            if not digest:
                parser.error("ADMIN_HASH가 설정되지 않았습니다.")

        else:
            if name == "admin":
                parser.error("admin은 bootstrap으로 생성하세요.")

            role = args.role

        # 7. 기존 조직을 ID로 조회
        if args.org_id is not None:
            org = db.get(Organization, args.org_id)

            if org is None:
                parser.error("존재하지 않는 조직입니다.")

        # 8. 새로운 조직 생성
        elif args.action == "create" and args.new_org is not None:
            org_name = args.new_org.strip()

            if not 1 <= len(org_name) <= 80 or role != "owner":
                parser.error("조직명과 owner 권한을 확인하세요.")

            # 동일한 이름이 존재하더라도 새로운 조직 생성
            org = Organization(name=org_name)

            db.add(org)
            db.flush()

        else:
            parser.error("--org-id 또는 --new-org를 지정하세요.")

        if args.action == "create":
            digest = read_hash()

        # 9. 계정 저장
        db.add(Account(
            username=name,
            org_id=org.id,
            role=role,
            password_hash=digest
        ))

        organization_id = org.id

    print(f"계정 생성 완료: {name}, 조직 ID: {organization_id}")


if __name__ == "__main__":
    main()