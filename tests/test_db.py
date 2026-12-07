from skillbridge import db


def test_init_db_creates_demo_course_and_users(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "test.db")
    db.init_db()

    with db.db() as conn:
        course = conn.execute("SELECT code, name FROM courses").fetchone()
        users = conn.execute("SELECT name FROM users ORDER BY id").fetchall()
        lessons = conn.execute("SELECT COUNT(*) AS n FROM lessons").fetchone()["n"]

    assert course["code"] == "BRIDGE2026"
    assert [row["name"] for row in users] == ["小李", "王阿姨", "陈伯", "林琳"]
    assert lessons == 4


def test_award_badges_is_idempotent(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "test.db")
    db.init_db()

    with db.db() as conn:
        db.award_badges(conn, 1)
        db.award_badges(conn, 1)
        badges = [
            row["badge"]
            for row in conn.execute("SELECT badge FROM badges WHERE user_id = 1 ORDER BY badge")
        ]

    assert badges.count("first_teach") == 1
    assert badges.count("first_learn") == 1
    assert badges.count("both_sides") == 1
