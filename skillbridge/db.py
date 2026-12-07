# -*- coding: utf-8 -*-
"""SQLite connection, schema bootstrap and demo seed data."""

from __future__ import annotations

import os
import sqlite3
import sys
from contextlib import contextmanager
from pathlib import Path

from .auth import hash_password

if getattr(sys, "frozen", False):
    RESOURCE_DIR = Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent)) / "skillbridge"
    DATA_DIR = Path(sys.executable).resolve().parent / "data"
else:
    RESOURCE_DIR = Path(__file__).resolve().parent
    DATA_DIR = RESOURCE_DIR / "data"

DB_PATH = Path(os.environ.get("SKILLBRIDGE_DB", DATA_DIR / "skillbridge.db"))
SCHEMA_PATH = RESOURCE_DIR / "schema.sql"


@contextmanager
def db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    with db() as conn:
        conn.executescript(schema)
        _seed_if_empty(conn)


def reset_db() -> None:
    if DB_PATH.exists():
        DB_PATH.unlink()
    init_db()


def _seed_if_empty(conn) -> None:
    count = conn.execute("SELECT COUNT(*) AS n FROM courses").fetchone()["n"]
    if count:
        return

    conn.execute(
        "INSERT INTO courses (id, code, name, description) VALUES (1, ?, ?, ?)",
        (
            "BRIDGE2026",
            "代际数字素养微课堂",
            "一门把数字技能和生活手艺放在同一个微课广场里的课程。",
        ),
    )

    demo_hash = hash_password("123456")
    users = [
        (1, 1, "小李", "微信,手机基础,拍照", "红烧肉,缝纫"),
        (2, 1, "王阿姨", "红烧肉,家常菜,缝纫", "微信,手机挂号"),
        (3, 1, "陈伯", "木工,手作,老物件修复", "智能手机,视频通话"),
        (4, 1, "林琳", "手机挂号,网购,防诈", "木工,书法"),
    ]
    for user_id, course_id, name, teach, learn in users:
        conn.execute(
            """INSERT INTO users
               (id, course_id, name, password_hash, teach_tags, learn_tags)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (user_id, course_id, name, demo_hash, teach, learn),
        )

    lessons = [
        (
            1, 1, "微信发送实时位置：3 步学会", "digital",
            "微信,防走失,手机基础",
            "学完后，能独立给家人发送一次实时位置。",
            "打开和家人的聊天窗口\n点击输入框旁的 +\n选择“位置”\n点击“发送位置”\n让对方确认能看到",
            "请给一位家人发送一次实时位置，并让对方回复“看到了”。",
            "一张对方回复“看到了”的截图，或一句操作说明。",
        ),
        (
            2, 2, "红烧肉：从选肉到收汁", "craft",
            "家常菜,红烧肉,厨房",
            "学完后，能独立做出一盘颜色红亮、肥而不腻的红烧肉。",
            "选带皮五花肉，切成 3 厘米见方\n冷水下锅焯水，捞出沥干\n小火炒糖色，放入肉块翻匀\n加生抽、老抽、姜片和热水\n小火炖 40 分钟，最后大火收汁",
            "按步骤做一次红烧肉，记录你遇到的第一个问题。",
            "成品照片 + 一句“火候/调味”的操作说明。",
        ),
        (
            3, 3, "木工入门：做一只小板凳", "craft",
            "木工,手作,工具",
            "学完后，能看懂小板凳的 4 个基本结构，并完成一次安全划线。",
            "认识锯、刨、砂纸和夹具\n在木料上画出凳面和 4 条腿的尺寸\n先划线，再让有经验的人检查\n在有人看护的情况下练习锯直线\n打磨边角，检查稳定性",
            "在安全环境中完成一次划线练习，并拍下你的划线。",
            "划线照片 + 一句“哪里最容易量错”的说明。",
        ),
        (
            4, 4, "手机挂号：不再让子女帮忙", "digital",
            "挂号,医院,手机",
            "学完后，能独立完成一次医院挂号，并知道在哪里查看就诊信息。",
            "打开医院公众号或 App\n选择院区、科室和日期\n选择医生和时段\n确认就诊人信息并支付\n在“我的挂号”里查看记录",
            "在家人陪同下完成一次挂号演练，不需要真的付款。",
            "挂号页截图 + 一句“下一步要点哪里”的说明。",
        ),
    ]
    for lesson in lessons:
        conn.execute(
            """INSERT INTO lessons
               (id, author_id, title, category, tags, goal, steps, task, evidence)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            lesson,
        )

    conn.execute(
        """INSERT INTO learning_records
           (id, lesson_id, learner_id, status, evidence_text, started_at, submitted_at, completed_at)
           VALUES (1, 1, 2, 'completed', ?, '2026-11-10 09:00:00', '2026-11-10 09:30:00', '2026-11-10 10:00:00')""",
        ("已按步骤给女儿发了位置，她回复“看到了”。",),
    )
    conn.execute(
        """INSERT INTO learning_records
           (id, lesson_id, learner_id, status, evidence_text, started_at, submitted_at, completed_at)
           VALUES (2, 2, 1, 'completed', ?, '2026-11-11 18:00:00', '2026-11-11 19:30:00', '2026-11-11 20:00:00')""",
        ("第一次做，糖色有点深，但味道很好；照片发给家人看了。",),
    )
    conn.execute(
        """INSERT INTO learning_records
           (id, lesson_id, learner_id, status, evidence_text, started_at, submitted_at)
           VALUES (3, 1, 4, 'submitted', ?, '2026-11-12 20:00:00', '2026-11-12 20:30:00')""",
        ("给妈妈发了位置，截图在这里；但“共享实时位置”和“发送位置”还是有点分不清。",),
    )
    conn.execute(
        """INSERT INTO learning_records
           (id, lesson_id, learner_id, status, evidence_text, started_at)
           VALUES (4, 3, 1, 'started', '', '2026-11-13 19:00:00')"""
    )

    conn.execute(
        """INSERT INTO feedbacks
           (id, learning_id, teacher_id, clarity, usability, would_learn_again, comment)
           VALUES (1, 1, 1, 5, 5, 5, '王阿姨一次就学会了，步骤记得很牢。')"""
    )
    conn.execute(
        """INSERT INTO feedbacks
           (id, learning_id, teacher_id, clarity, usability, would_learn_again, comment)
           VALUES (2, 2, 2, 4, 4, 5, '火候讲得很清楚，下一次可以试试少放一点糖。')"""
    )

    for user_id in (1, 2, 3, 4):
        award_badges(conn, user_id)


def award_badges(conn, user_id: int) -> None:
    published = conn.execute(
        "SELECT COUNT(*) AS n FROM lessons WHERE author_id = ? AND status = 'published'",
        (user_id,),
    ).fetchone()["n"]
    learned = conn.execute(
        "SELECT COUNT(*) AS n FROM learning_records WHERE learner_id = ? AND status = 'completed'",
        (user_id,),
    ).fetchone()["n"]

    if published:
        conn.execute(
            "INSERT OR IGNORE INTO badges (user_id, badge) VALUES (?, 'first_teach')",
            (user_id,),
        )
    if learned:
        conn.execute(
            "INSERT OR IGNORE INTO badges (user_id, badge) VALUES (?, 'first_learn')",
            (user_id,),
        )
    if published and learned:
        conn.execute(
            "INSERT OR IGNORE INTO badges (user_id, badge) VALUES (?, 'both_sides')",
            (user_id,),
        )

    stats = conn.execute(
        "SELECT COUNT(*) AS n, AVG(clarity) AS avg_clarity FROM feedbacks WHERE teacher_id = ?",
        (user_id,),
    ).fetchone()
    if stats["n"] >= 3 and stats["avg_clarity"] is not None and stats["avg_clarity"] >= 4.5:
        conn.execute(
            "INSERT OR IGNORE INTO badges (user_id, badge) VALUES (?, 'well_received')",
            (user_id,),
        )
