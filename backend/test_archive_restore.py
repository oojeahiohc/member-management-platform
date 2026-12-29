import asyncio
import json
import os
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch
from urllib.parse import urlsplit

import jwt
from sqlalchemy import create_engine, event, func, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# 테스트 환경에서는 실제 Database 및 인증 환경 설정을 사용하지 않음
with patch.dict(os.environ, {
    "DATABASE_URL": "sqlite:///:memory:",
    "JWT_SECRET": "archive-test-secret-key-for-local-testing",
    "APP_ORIGIN": "https://test.invalid"
}):
    import auth
    from app.database import Base, get_db
    from app.main import app
    from app.models.account import Account, Membership, Organization
    from app.models.field import Field
    from app.models.member_entity import Member


async def asgi_request(method, url, headers, body):
    # HTTP Client 의존성 없이 ASGI 요청과 응답을 전달
    parsed = urlsplit(url)
    messages = []
    received = False

    async def receive():
        nonlocal received
        if not received:
            received = True
            return {"type": "http.request", "body": body, "more_body": False}
        await asyncio.Event().wait()

    async def send(message):
        messages.append(message)

    await app({
        "type": "http", "asgi": {"version": "3.0", "spec_version": "2.4"},
        "http_version": "1.1", "method": method, "scheme": "https",
        "path": parsed.path, "query_string": parsed.query.encode(),
        "root_path": "", "headers": headers,
        "client": ("127.0.0.1", 12345), "server": ("test.invalid", 443)
    }, receive, send)

    status = next(message["status"] for message in messages if message["type"] == "http.response.start")
    content = b"".join(message.get("body", b"") for message in messages if message["type"] == "http.response.body")
    return status, json.loads(content)


class ArchiveRestoreTest(unittest.TestCase):
    def setUp(self):
        engine = create_engine(
            "sqlite:///:memory:",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool
        )
        self.addCleanup(engine.dispose)

        @event.listens_for(engine, "connect")
        def enable_foreign_keys(connection, _):
            connection.execute("PRAGMA foreign_keys=ON")

        Base.metadata.create_all(engine)
        self.Session = sessionmaker(bind=engine)

        def test_db():
            with self.Session.begin() as db:
                yield db

        self.enterContext(patch.dict(app.dependency_overrides, {get_db: test_db}))
        self.enterContext(patch.object(auth, "secret", "archive-test-secret-key-for-local-testing"))
        self.enterContext(patch.object(auth, "app_origins", {"https://test.invalid"}))

        with self.Session.begin() as db:
            db.add_all([
                Organization(id=1, name="기존 조직"),
                Organization(id=2, name="다른 조직"),
                Organization(id=3, name="다른 보관 조직", archived=True),
                *[Account(id=i, username=f"test{i}", password_hash="test-password") for i in range(1, 6)]
            ])
            db.flush()
            db.add_all([
                Membership(account_id=1, org_id=1, role="owner", accepted=True),
                Membership(account_id=2, org_id=1, role="viewer", accepted=True),
                Membership(account_id=3, org_id=1, role="viewer", accepted=False),
                Membership(account_id=4, org_id=2, role="owner", accepted=True),
                Membership(account_id=4, org_id=3, role="owner", accepted=True),
                Membership(account_id=5, org_id=1, role="owner", accepted=False),
                Field(id=10, org_id=1, label="점수", kind="integer", options=[],
                      required=True, visible=True, position=1, statistics=["sum", "average"]),
                Field(id=11, org_id=1, label="소속", kind="choice", options=["A", "B"],
                      required=False, visible=False, position=2, statistics=["distribution"], archived=True),
                Field(id=20, org_id=2, label="타 조직 항목", kind="text", options=[],
                      required=False, visible=True, position=1, archived=True),
                Member(member_id=1, member_no=1, org_id=1, name="활성 회원", age=29, gender="여성", region="서울",
                       email="test@example.invalid", extra={"10": 0, "11": "A"}, active=True),
                Member(member_id=2, member_no=2, org_id=1, name="비활성 회원", age=30, gender="남성", region="대구",
                       extra={"10": 17, "11": "B"}, active=False)
            ])

    def request(self, method, url, *, account_id=1, org_id=None, data=None, status=200, csrf=True,
                origin="https://test.invalid"):
        headers = [(b"origin", origin.encode()), (b"content-type", b"application/json")]
        if account_id is not None:
            token = jwt.encode({
                "sub": str(account_id),
                "exp": datetime.now(timezone.utc) + timedelta(minutes=5),
                "jti": f"test-{account_id}",
                "csrf": "test-csrf",
                "ver": auth.token_version("test-password")
            }, auth.secret, algorithm="HS256")
            headers.append((b"cookie", f"{auth.COOKIE_NAME}={token}".encode()))
        if csrf:
            headers.append((b"x-csrf-token", b"test-csrf"))
        if org_id is not None:
            headers.append((b"x-organization", str(org_id).encode()))

        body = json.dumps(data).encode() if data is not None else b""
        actual, result = asyncio.run(asgi_request(method, url, headers, body))
        self.assertEqual(actual, status, result)
        return result

    def test_field_restore_preserves_existing_values_and_settings(self):
        field = self.request("GET", "/fields", org_id=1)[0]
        self.assertEqual(self.request("GET", "/members/1", org_id=1)["extra"], {"10": 0})

        self.request("DELETE", "/fields/10", org_id=1)
        self.assertEqual(self.request("GET", "/fields", org_id=1), [])
        archived = self.request("GET", "/fields/archived", org_id=1)
        self.assertEqual([item["id"] for item in archived], [10, 11])
        self.assertEqual(archived[0], field)

        detail = self.request("GET", "/members/1", org_id=1)
        self.assertEqual(detail["extra"], {})
        update = {key: value for key, value in detail.items() if key not in ("member_id", "member_no", "registered_date", "active")}
        update["name"] = "보관 중 수정"
        self.request("PUT", "/members/1", org_id=1, data=update)
        newcomer = self.request("POST", "/members", org_id=1, status=201, data={
            "name": "보관 중 등록", "age": 22, "gender": "남성", "region": "서울", "extra": {}
        })

        self.assertEqual(self.request("PATCH", "/fields/10/restore", org_id=1), field)
        self.assertEqual(self.request("PATCH", "/fields/10/restore", org_id=1), field)
        self.assertEqual(self.request("GET", "/fields", org_id=1), [field])
        self.assertEqual([item["id"] for item in self.request("GET", "/fields/archived", org_id=1)], [11])

        active = self.request("GET", "/members/1", org_id=1)
        self.assertEqual((active["name"], active["extra"], active["active"]), ("보관 중 수정", {"10": 0}, True))
        inactive = self.request("GET", "/members?active=false", org_id=1)
        self.assertEqual([(row["member_id"], row["extra"], row["active"]) for row in inactive], [(2, {"10": 17}, False)])
        self.assertEqual(self.request("GET", f"/members/{newcomer['member_id']}", org_id=1)["extra"], {})

        with self.Session() as db:
            self.assertEqual(db.get(Member, 1).extra, {"10": 0, "11": "A"})
            self.assertEqual(db.get(Member, 2).extra, {"10": 17, "11": "B"})
            self.assertEqual(db.get(Member, 1).email, "test@example.invalid")

        # 목록 숨김 설정과 기존 선택지, 상세 화면의 입력값도 유지
        choice = self.request("PATCH", "/fields/11/restore", org_id=1)
        self.assertEqual(choice, archived[1])
        self.assertFalse(choice["visible"])
        self.assertEqual(self.request("GET", "/members/1", org_id=1)["extra"], {"10": 0, "11": "A"})
        self.assertEqual(self.request("GET", "/members/2", org_id=1)["extra"], {"10": 17, "11": "B"})

    def test_field_restore_requires_owner_and_current_organization(self):
        self.request("DELETE", "/fields/10", org_id=1)
        self.request("GET", "/fields/archived", account_id=2, org_id=1, status=403)
        self.request("PATCH", "/fields/10/restore", account_id=2, org_id=1, status=403)
        self.request("PATCH", "/fields/10/restore", account_id=3, org_id=1, status=403)
        self.request("PATCH", "/fields/10/restore", account_id=4, org_id=2, status=404)
        self.request("PATCH", "/fields/20/restore", org_id=1, status=404)
        self.request("PATCH", "/fields/10/restore", status=403)
        self.request("PATCH", "/fields/10/restore", account_id=None, org_id=1, status=401)
        self.request("PATCH", "/fields/10/restore", org_id=1, csrf=False, status=403)
        self.request("PATCH", "/fields/10/restore", org_id=1, origin="https://other.invalid", status=403)
        self.request("PUT", "/fields/10", org_id=1, status=404, data={"label": "점수", "kind": "integer"})

        other = self.request("GET", "/fields/archived", account_id=4, org_id=2)
        self.assertEqual([item["id"] for item in other], [20])
        self.assertEqual(self.request("GET", "/fields", org_id=1), [])
        with self.Session() as db:
            self.assertTrue(db.get(Field, 10).archived)
            self.assertTrue(db.get(Field, 20).archived)

    def test_restored_required_field_rejects_stale_member_edits(self):
        self.request("DELETE", "/fields/10", org_id=1)
        old_detail = self.request("GET", "/members/1", org_id=1)
        newcomer = self.request("POST", "/members", org_id=1, status=201, data={
            "name": "보관 중 등록", "age": 22, "gender": "남성", "region": "서울", "extra": {}
        })

        self.request("PATCH", "/fields/10/restore", org_id=1)
        old_form = {key: value for key, value in old_detail.items() if key not in ("member_id", "member_no", "registered_date", "active")}
        old_form["name"] = "오래된 입력 폼"
        self.request("PUT", "/members/1", org_id=1, data=old_form, status=409)
        restored = self.request("GET", "/members/1", org_id=1)
        self.assertEqual((restored["name"], restored["extra"]), ("활성 회원", {"10": 0}))

        path = f"/members/{newcomer['member_id']}"
        detail = self.request("GET", path, org_id=1)
        self.assertEqual(detail["extra"], {})
        form = {key: value for key, value in detail.items() if key not in ("member_id", "member_no", "registered_date", "active")}
        self.request("PUT", path, org_id=1, data=form, status=422)
        form["extra"] = {"10": 0}
        self.request("PUT", path, org_id=1, data=form)
        self.assertEqual(self.request("GET", path, org_id=1)["extra"], {"10": 0})

    def test_member_numbers_are_independent_and_preserved(self):
        form = {"name": "신규 회원", "age": 25, "gender": "남성", "region": "제주", "extra": {"10": 0}}
        first_org = self.request("POST", "/members", org_id=1, status=201, data=form)
        self.assertEqual(first_org["member_no"], 3)

        other_form = {**form, "extra": {}}
        second_org = self.request("POST", "/members", account_id=4, org_id=2, status=201, data=other_form)
        self.assertEqual(second_org["member_no"], 1)
        self.assertNotEqual(first_org["member_id"], second_org["member_id"])

        first_path = f"/members/{first_org['member_id']}"
        self.request("PATCH", first_path + "/status", org_id=1, data={"active": False})
        next_member = self.request("POST", "/members", org_id=1, status=201, data=form)
        self.assertEqual(next_member["member_no"], 4)
        self.request("PATCH", first_path + "/status", org_id=1, data={"active": True})
        self.assertEqual(self.request("GET", first_path, org_id=1)["member_no"], 3)
        self.assertEqual([row["member_no"] for row in self.request("GET", "/members", org_id=1)], [1, 3, 4])
        self.assertEqual([row["member_no"] for row in self.request("GET", "/members", account_id=4, org_id=2)], [1])

    def test_member_registration_date_is_generated_and_preserved(self):
        form = {"name": "신규 회원", "age": 25, "gender": "남성", "region": "제주", "extra": {"10": 0}}
        self.request("POST", "/members", org_id=1, status=422, data={**form, "registered_date": "2000-01-01"})
        member = self.request("POST", "/members", org_id=1, status=201, data=form)

        with self.Session() as db:
            today = db.scalar(select(func.current_date())).isoformat()
            self.assertEqual(member["registered_date"], today)
            self.assertEqual(db.get(Member, member["member_id"]).registered_date.isoformat(), today)

        path = f"/members/{member['member_id']}"
        detail = self.request("GET", path, org_id=1)
        self.assertEqual(detail["registered_date"], today)
        update = {**form, "name": "수정 회원", "version": detail["version"]}
        self.request("PUT", path, org_id=1, status=422, data={**update, "registered_date": "2000-01-01"})
        self.request("PUT", path, org_id=1, data=update)
        self.assertEqual(self.request("GET", path, org_id=1)["registered_date"], today)
        self.assertEqual(self.request("GET", "/members", org_id=1)[-1]["registered_date"], today)

    def test_organization_restore_preserves_members_and_memberships(self):
        spaces = self.request("GET", "/spaces")
        fields = self.request("GET", "/fields", org_id=1)
        archived_fields = self.request("GET", "/fields/archived", org_id=1)
        staff = self.request("GET", "/staff", org_id=1)
        active = self.request("GET", "/members", org_id=1)
        inactive = self.request("GET", "/members?active=false", org_id=1)

        self.assertEqual(self.request("DELETE", "/space", org_id=1), {"archived": True})
        self.assertEqual(self.request("GET", "/spaces"), [])
        self.assertEqual(self.request("GET", "/spaces/archived"), spaces)
        self.assertEqual(self.request("GET", "/spaces/archived", account_id=2)[0]["role"], "viewer")
        self.assertEqual(self.request("GET", "/spaces/archived", account_id=3), [])
        self.assertEqual([row["id"] for row in self.request("GET", "/spaces/archived", account_id=4)], [3])
        self.request("GET", "/spaces/archived", account_id=None, status=401)
        self.request("GET", "/members", org_id=1, status=403)
        self.request("GET", "/members", account_id=2, org_id=1, status=403)
        self.request("GET", "/fields/archived", org_id=1, status=403)
        self.request("PATCH", "/fields/11/restore", org_id=1, status=403)
        self.request("POST", "/spaces/1/accept", account_id=3, status=404)

        with self.Session() as db:
            self.assertEqual(db.get(Member, 1).extra, {"10": 0, "11": "A"})
            self.assertEqual(db.get(Member, 2).extra, {"10": 17, "11": "B"})
            self.assertFalse(db.get(Member, 2).active)

        for account_id in (2, 3, 5):
            self.request("PATCH", "/spaces/1/restore", account_id=account_id, status=403)
        self.request("PATCH", "/spaces/1/restore", account_id=4, org_id=2, status=404)
        self.request("PATCH", "/spaces/1/restore", account_id=None, status=401)
        self.request("PATCH", "/spaces/1/restore", csrf=False, status=403)
        self.request("PATCH", "/spaces/1/restore", origin="https://other.invalid", status=403)
        self.assertEqual(self.request("GET", "/spaces"), [])

        with self.Session.begin() as db:
            db.get(Account, 1).active = False
        self.request("PATCH", "/spaces/1/restore", status=401)
        with self.Session.begin() as db:
            db.get(Account, 1).active = True

        self.assertEqual(self.request("PATCH", "/spaces/1/restore"), {"archived": False})
        self.assertEqual(self.request("PATCH", "/spaces/1/restore"), {"archived": False})
        self.assertEqual(self.request("GET", "/spaces"), spaces)
        self.assertEqual(self.request("GET", "/spaces/archived"), [])
        self.assertEqual(self.request("GET", "/fields", org_id=1), fields)
        self.assertEqual(self.request("GET", "/fields/archived", org_id=1), archived_fields)
        self.assertEqual(self.request("GET", "/staff", org_id=1), staff)
        self.assertEqual(self.request("GET", "/members", account_id=2, org_id=1), active)
        self.assertEqual(self.request("GET", "/members?active=false", org_id=1), inactive)
        self.assertFalse(self.request("GET", "/spaces", account_id=3)[0]["accepted"])
        self.request("GET", "/members", account_id=3, org_id=1, status=403)

        with self.Session() as db:
            self.assertEqual(db.get(Member, 1).email, "test@example.invalid")
            self.assertEqual(db.get(Member, 1).extra, {"10": 0, "11": "A"})
            self.assertEqual(db.get(Member, 2).extra, {"10": 17, "11": "B"})
            self.assertTrue(db.get(Field, 11).archived)
            self.assertTrue(db.get(Organization, 3).archived)
