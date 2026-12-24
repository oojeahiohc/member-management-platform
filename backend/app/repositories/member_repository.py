# 1. 전체 회원 조회
def find_all(db):
    # fetchall(): 조회된 모든 Row 반환
    rows = db.execute(
        "SELECT * FROM member ORDER BY member_id"
    ).fetchall()

    # 각 Row를 Dict로 변환하여 List 반환
    return [dict(row) for row in rows]


# 2. 회원 상세 조회
def find_by_id(db, member_id):
    # ?: SQL에 값을 바인딩하기 위한 Placeholder
    # fetchone(): 조회된 Row 한 개 반환
    row = db.execute(
        "SELECT * FROM member WHERE member_id = ?",
        (member_id,)
    ).fetchone()

    return dict(row) if row else None


# 3. 회원 등록
def create(db, member):
    cursor = db.execute(
        "INSERT INTO member (name, age, gender, region) VALUES (?, ?, ?, ?)",
        (member.name, member.age, member.gender, member.region)
    )

    # lastrowid: INSERT 시 자동 생성된 회원 번호
    return find_by_id(db, cursor.lastrowid)


# 4. 회원 수정
def update(db, member_id, member):
    cursor = db.execute(
        "UPDATE member SET name = ?, age = ?, gender = ?, region = ? WHERE member_id = ?",
        (member.name, member.age, member.gender, member.region, member_id)
    )

    # rowcount: SQL 실행으로 영향을 받은 Row 개수
    return cursor.rowcount > 0


# 5. 회원 삭제
def delete(db, member_id):
    cursor = db.execute(
        "DELETE FROM member WHERE member_id = ?",
        (member_id,)
    )

    return cursor.rowcount > 0