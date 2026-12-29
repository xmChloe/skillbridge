from skillbridge import db


def test_init_db_seeds_honest_sample_drills_and_zero_fake_clicks(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "test.db")
    monkeypatch.setattr(db, "UPLOAD_DIR", tmp_path / "uploads")
    db.init_db()

    with db.db() as conn:
        course = conn.execute("SELECT code FROM courses").fetchone()
        users = conn.execute("SELECT name, is_sample FROM users ORDER BY id").fetchall()
        drills = conn.execute("SELECT title, is_sample FROM drills ORDER BY id").fetchall()
        steps = conn.execute("SELECT COUNT(*) AS n FROM drill_steps").fetchone()["n"]
        runs = conn.execute("SELECT COUNT(*) AS n FROM practice_runs").fetchone()["n"]
        clicks = conn.execute("SELECT COUNT(*) AS n FROM click_events").fetchone()["n"]

    assert course["code"] == "BRIDGE2026"
    assert [u["name"] for u in users] == ["小李", "王阿姨", "林琳"]
    assert all(u["is_sample"] == 1 for u in users)
    assert len(drills) == 7
    assert all(d["is_sample"] == 1 and "示例" in d["title"] for d in drills)
    assert steps == 22
    # Must NEVER fabricate real user runs or clicks in seed DB
    assert runs == 0
    assert clicks == 0


def test_heatmap_aggregates_real_runs_and_traps(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "heat.db")
    monkeypatch.setattr(db, "UPLOAD_DIR", tmp_path / "uploads")
    db.init_db()

    with db.db() as conn:
        step1 = conn.execute(
            "SELECT id FROM drill_steps WHERE drill_id = 1 AND step_order = 1"
        ).fetchone()["id"]
        cur = conn.execute(
            """INSERT INTO practice_runs
               (drill_id, mode, total_steps, completed_steps, trap_hits, passed, duration_sec, completed_at)
               VALUES (1, 'exam', 3, 3, 2, 1, 25, '2026-12-29 10:00:00')"""
        )
        run_id = cur.lastrowid
        conn.execute(
            """INSERT INTO click_events (run_id, drill_id, step_id, x, y, outcome, trap_label)
               VALUES (?, 1, ?, 0.5, 0.2, 'trap', '假VIP挂号广告')""",
            (run_id, step1),
        )
        conn.execute(
            """INSERT INTO click_events (run_id, drill_id, step_id, x, y, outcome, trap_label)
               VALUES (?, 1, ?, 0.15, 0.9, 'hit', '')""",
            (run_id, step1),
        )
        report = db.get_drill_heatmap(conn, 1)

    assert report["stats"]["total_runs"] == 1
    assert report["stats"]["pass_rate"] == 100.0
    assert report["stats"]["exam_pass_rate"] == 100.0
    assert report["stats"]["trap_clicks"] == 1
    assert report["stats"]["hit_clicks"] == 1
    assert report["top_traps"][0]["count"] == 1
    assert "假VIP挂号广告" in report["top_traps"][0]["label"]
