import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from datetime import datetime, timedelta, timezone


class SQLiteMigrationTest(unittest.TestCase):
    def setUp(self):
        # 실제 .env와 member.db 대신 테스트마다 별도의 Database 사용
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "member.db"
        self.db = sqlite3.connect(self.path)
        self.addCleanup(self.db.close)

    def alembic(self, *args):
        self.db.commit()
        return subprocess.run(
            [sys.executable, "-B", "-m", "alembic", *args],
            cwd=Path(__file__).resolve().parent,
            env={**os.environ, "DATABASE_URL": "sqlite:///" + self.path.as_posix(), "PYTHONUTF8": "1"},
            check=True, capture_output=True, encoding="utf-8"
        )

    def test_fresh_database_and_repeat_upgrade(self):
        self.alembic("upgrade", "head")
        self.alembic("upgrade", "head")
        self.alembic("check")
        self.assertEqual(self.db.execute("SELECT version_num FROM alembic_version").fetchone(), ("0012",))
        self.assertEqual(self.db.execute("SELECT count(*) FROM account").fetchone(), (0,))
        self.assertEqual(self.db.execute("PRAGMA foreign_key_check").fetchall(), [])

    def test_resume_partial_scope_and_preserve_data(self):
        self.alembic("upgrade", "0004")
        self.db.executescript("""
            INSERT INTO account (username, password_hash, org_id, role, active)
            VALUES ('admin', 'test', 1, 'owner', 1);
            INSERT INTO member (name, age, gender, region, email)
            VALUES ('기존 회원', 29, '여성', '서울', 'test@example.invalid'),
                   ('삭제 회원', 20, '남성', '대구', NULL);
            DELETE FROM member WHERE member_id = 2;
            ALTER TABLE member ADD COLUMN org_id INTEGER;
        """)
        self.alembic("upgrade", "0008")
        self.db.execute("""
            INSERT INTO custom_field (org_id, label, kind, options, required, visible, position, archived)
            VALUES (1, '점수', 'integer', '[]', 0, 1, 1, 0)
        """)
        self.db.execute("UPDATE member SET extra = ?", (json.dumps({"1": 0}),))
        self.alembic("upgrade", "head")

        row = self.db.execute("SELECT member_id, name, email, org_id, active, extra, member_no, registered_date FROM member").fetchone()
        self.assertEqual(row[:5], (1, "기존 회원", "test@example.invalid", 1, 1))
        self.assertEqual(json.loads(row[5]), {"1": 0})
        self.assertEqual(row[6], 1)
        self.assertIsNone(row[7])
        stats = self.db.execute("SELECT statistics FROM custom_field").fetchone()[0]
        self.assertEqual(json.loads(stats), ["count", "sum", "average"])
        link = self.db.execute("SELECT account_id, org_id, role, accepted FROM membership").fetchone()
        self.assertEqual(link, (1, 1, "owner", 1))
        self.assertEqual(self.db.execute("PRAGMA foreign_key_check").fetchall(), [])
        year = datetime.now(timezone(timedelta(hours=9))).year
        self.assertEqual(self.db.execute("SELECT age, age_base_year FROM member").fetchone(), (29, year))
        added = self.db.execute("""
            INSERT INTO member (name, age, gender, region, org_id, extra, active, member_no, age_base_year)
            VALUES ('신규 회원', 30, '남성', '서울', 1, '{}', 1, 2, ?)
        """, (year,))
        self.assertEqual(added.lastrowid, 3)
        self.assertEqual(self.db.execute("SELECT registered_date = CURRENT_DATE FROM member WHERE member_id = 3").fetchone(), (1,))

    def test_member_number_backfill_and_constraints(self):
        self.alembic("upgrade", "0009")
        self.db.executescript("""
            INSERT INTO organization (id, name, archived) VALUES (2, '다른 조직', 0);
            INSERT INTO member (member_id, org_id, name, age, gender, region, extra, active)
            VALUES (5, 1, '첫 회원', 20, '남성', '서울', '{}', 1),
                   (7, 2, '타 조직 첫 회원', 20, '남성', '대구', '{}', 1),
                   (9, 1, '비활성 회원', 20, '남성', '부산', '{}', 0),
                   (12, 2, '타 조직 둘째 회원', 20, '남성', '제주', '{}', 1);
        """)
        self.alembic("upgrade", "head")
        rows = self.db.execute("""
            SELECT member_id, org_id, member_no, active FROM member ORDER BY member_id
        """).fetchall()
        self.assertEqual(rows, [(5, 1, 1, 1), (7, 2, 1, 1), (9, 1, 2, 0), (12, 2, 2, 1)])

        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("UPDATE member SET member_no = 1 WHERE member_id = 9")
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("UPDATE member SET member_no = 0 WHERE member_id = 9")
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("UPDATE member SET member_no = NULL WHERE member_id = 9")

    def test_missing_admin_rolls_back_schema_and_data(self):
        self.alembic("upgrade", "0002")
        self.db.execute("""
            INSERT INTO member (name, age, gender, region) VALUES ('기존 회원', 29, '여성', '서울')
        """)
        with self.assertRaises(subprocess.CalledProcessError) as error:
            self.alembic("upgrade", "head")
        self.assertIn("기존 admin 계정을 먼저 이전하세요.", error.exception.stderr)
        self.assertEqual(self.db.execute("SELECT version_num FROM alembic_version").fetchone(), ("0002",))
        self.assertEqual(self.db.execute("SELECT name FROM member").fetchall(), [("기존 회원",)])
        self.assertIsNone(self.db.execute("SELECT name FROM sqlite_master WHERE name='account'").fetchone())
