import unittest
from datetime import date
from types import SimpleNamespace
from unittest.mock import Mock

from pydantic import ValidationError
from sqlalchemy.dialects import postgresql

from app.models.member import MemberRequest, MemberUpdateRequest
from app.services import member_service as service


class MemberUpdateTest(unittest.TestCase):
    def setUp(self):
        self.row = SimpleNamespace(
            member_id=7, member_no=2, org_id=3, name="기존", age=29, gender="여성", region="서울",
            registered_date=date(2025, 1, 1),
            extra={"1": 0, "2": "보관된 값"}, active=True
        )
        self.db = Mock()
        self.db.scalar.return_value = self.row
        self.db.scalars.return_value.all.return_value = [
            SimpleNamespace(id=1, kind="integer", required=False)
        ]
        detail = service.get_member(self.db, 3, 7)
        self.form = detail.model_dump(exclude={"member_id", "member_no", "registered_date", "active"})

    def test_stale_edit_cannot_overwrite_age(self):
        self.row.age = 35
        self.form["name"] = "변경"
        with self.assertRaises(service.MemberConflict):
            service.update_member(self.db, 3, 7, MemberUpdateRequest(**self.form))
        self.assertEqual((self.row.name, self.row.age), ("기존", 35))

    def test_custom_field_change_also_causes_conflict(self):
        self.row.extra["1"] = 10
        with self.assertRaises(service.MemberConflict):
            service.update_member(self.db, 3, 7, MemberUpdateRequest(**self.form))
        self.assertEqual(self.row.extra["1"], 10)

    def test_update_locks_row_and_preserves_archived_values(self):
        self.assertEqual(self.form["extra"], {"1": 0})
        self.form["name"] = "변경"
        service.update_member(self.db, 3, 7, MemberUpdateRequest(**self.form))
        query = self.db.scalar.call_args.args[0]
        self.assertIn("FOR UPDATE", str(query.compile(dialect=postgresql.dialect())))
        self.assertEqual(self.row.name, "변경")
        self.assertEqual(self.row.extra, {"1": 0, "2": "보관된 값"})
        self.assertNotEqual(service.get_member(self.db, 3, 7).version, self.form["version"])

    def test_update_requires_version(self):
        del self.form["version"]
        with self.assertRaises(ValidationError):
            MemberUpdateRequest(**self.form)

    def test_create_and_update_accept_all_regions(self):
        regions = [
            "서울", "부산", "대구", "인천", "대전", "울산", "세종",
            "경기", "충청", "경상", "강원", "전라", "제주"
        ]
        create_form = {key: value for key, value in self.form.items() if key != "version"}
        for region in regions:
            with self.subTest(region=region):
                self.assertEqual(MemberRequest(**{**create_form, "region": region}).region, region)
                self.assertEqual(MemberUpdateRequest(**{**self.form, "region": region}).region, region)

        with self.assertRaises(ValidationError):
            MemberRequest(**{**create_form, "region": "기타"})
