# -*- coding: utf-8 -*-
"""SkillBridge 微课互学系统 · a small WSGI app for a solo course project."""

from __future__ import annotations

import mimetypes
import os
import re
import subprocess
import sys
import threading
import time
import traceback
import webbrowser
from http import HTTPStatus
from pathlib import Path
from socketserver import ThreadingMixIn
from urllib.parse import parse_qs, quote
from wsgiref.simple_server import WSGIRequestHandler, WSGIServer, make_server

from jinja2 import Environment, FileSystemLoader, select_autoescape

from . import auth, db

if getattr(sys, "frozen", False):
    APP_DIR = Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent)) / "skillbridge"
else:
    APP_DIR = Path(__file__).resolve().parent
TEMPLATE_DIR = APP_DIR / "templates"
STATIC_DIR = APP_DIR / "static"

env = Environment(
    loader=FileSystemLoader(str(TEMPLATE_DIR)),
    autoescape=select_autoescape(["html", "xml"]),
)
env.filters["date_only"] = lambda value: (value or "")[:10]
env.filters["tags"] = lambda value: [t.strip() for t in (value or "").split(",") if t.strip()]
env.filters["steps"] = lambda value: [line.strip() for line in (value or "").splitlines() if line.strip()]

CATEGORIES = {
    "digital": "数字技能",
    "craft": "生活手艺",
}
BADGES = {
    "first_teach": ("初次开课", "发布了第一门微课"),
    "first_learn": ("学有所成", "完成了第一门微课"),
    "both_sides": ("教学相长", "既教过，也学过"),
    "well_received": ("好评老师", "收到 3 个以上反馈，平均清晰度 ≥ 4.5"),
}
STATUS_LABELS = {
    "started": "学习中",
    "submitted": "待反馈",
    "completed": "已完成",
}
env.globals.update(CATEGORIES=CATEGORIES, BADGES=BADGES, STATUS_LABELS=STATUS_LABELS)


# ---------------------------------------------------------------------------
# HTTP helpers
# ---------------------------------------------------------------------------

def render(template: str, ctx: dict, status: int = 200, **kwargs):
    context = dict(ctx)
    context.update(kwargs)
    context["BADGES"] = BADGES
    context["CATEGORIES"] = CATEGORIES
    context["STATUS_LABELS"] = STATUS_LABELS
    html = env.get_template(template).render(**context)
    return status, [("Content-Type", "text/html; charset=utf-8")], html.encode("utf-8")


def redirect(location: str, extra_headers=None):
    headers = [("Location", location)]
    if extra_headers:
        headers.extend(extra_headers)
    return 303, headers, b""


def parse_form(environ) -> dict:
    try:
        length = int(environ.get("CONTENT_LENGTH") or 0)
    except ValueError:
        length = 0
    if length <= 0 or length > 2_000_000:
        return {}
    raw = environ["wsgi.input"].read(length)
    data = parse_qs(raw.decode("utf-8", errors="replace"), keep_blank_values=True)
    return {key: values[0] for key, values in data.items()}


def q1(query: dict, key: str, default: str = "") -> str:
    values = query.get(key)
    return values[0] if values else default


def normalize_tags(value: str) -> str:
    parts = re.split(r"[,，、\s]+", (value or "").strip())
    seen = []
    for part in parts:
        part = part.strip()
        if part and part not in seen:
            seen.append(part)
    return ",".join(seen[:8])


def as_int(value, default=0) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def status_phrase(status: int) -> str:
    try:
        return HTTPStatus(status).phrase
    except ValueError:
        return "OK"


# ---------------------------------------------------------------------------
# Session / context
# ---------------------------------------------------------------------------

def load_user(conn, environ):
    token = auth.get_cookie(environ, "sb_session")
    if not token:
        return None
    row = conn.execute(
        """SELECT s.token AS session_token, s.csrf_token, s.expires_at,
                  u.id, u.name, u.teach_tags, u.learn_tags,
                  c.code AS course_code, c.name AS course_name
           FROM sessions s
           JOIN users u ON u.id = s.user_id
           JOIN courses c ON c.id = u.course_id
           WHERE s.token = ?""",
        (token,),
    ).fetchone()
    if not row:
        return None
    if row["expires_at"] < auth.now_str():
        conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
        return None
    return dict(row)


def make_ctx(conn, environ, path: str, query: dict) -> dict:
    user = load_user(conn, environ)
    return {
        "user": user,
        "csrf": user["csrf_token"] if user else "",
        "path": path,
        "msg": q1(query, "msg"),
        "error": "",
    }


def require_login(ctx: dict):
    if not ctx["user"]:
        target = auth.safe_next(ctx["path"])
        return redirect("/login?next=" + quote(target))
    return None


def csrf_ok(ctx: dict, form: dict) -> bool:
    return bool(ctx["user"]) and form.get("csrf") == ctx["user"]["csrf_token"]


# ---------------------------------------------------------------------------
# Small data helpers
# ---------------------------------------------------------------------------

def lesson_view(conn, row):
    data = dict(row)
    data["tags_list"] = [t.strip() for t in (data.get("tags") or "").split(",") if t.strip()]
    data["steps_list"] = [line.strip() for line in (data.get("steps") or "").splitlines() if line.strip()]
    stats = conn.execute(
        """SELECT COUNT(DISTINCT lr.id) AS completed,
                  AVG(f.clarity) AS avg_clarity
           FROM learning_records lr
           LEFT JOIN feedbacks f ON f.learning_id = lr.id
           WHERE lr.lesson_id = ? AND lr.status = 'completed'""",
        (data["id"],),
    ).fetchone()
    data["completed_count"] = stats["completed"] or 0
    data["avg_clarity"] = stats["avg_clarity"]
    return data


def fetch_lesson(conn, lesson_id: int):
    row = conn.execute(
        """SELECT l.*, u.name AS author_name
           FROM lessons l
           JOIN users u ON u.id = l.author_id
           WHERE l.id = ?""",
        (lesson_id,),
    ).fetchone()
    return lesson_view(conn, row) if row else None


def badge_list(conn, user_id: int):
    rows = conn.execute(
        "SELECT badge FROM badges WHERE user_id = ? ORDER BY created_at ASC",
        (user_id,),
    ).fetchall()
    result = []
    for row in rows:
        key = row["badge"]
        label, description = BADGES.get(key, (key, ""))
        result.append({"key": key, "label": label, "description": description})
    return result


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------

def page_dashboard(conn, ctx, form, query):
    user = ctx["user"]
    if not user:
        return require_login(ctx)

    published = conn.execute(
        "SELECT COUNT(*) AS n FROM lessons WHERE author_id = ? AND status = 'published'",
        (user["id"],),
    ).fetchone()["n"]
    learned = conn.execute(
        "SELECT COUNT(*) AS n FROM learning_records WHERE learner_id = ? AND status = 'completed'",
        (user["id"],),
    ).fetchone()["n"]
    received = conn.execute(
        "SELECT COUNT(*) AS n FROM feedbacks WHERE teacher_id = ?",
        (user["id"],),
    ).fetchone()["n"]
    badges = badge_list(conn, user["id"])

    continuing = [
        dict(row)
        for row in conn.execute(
            """SELECT lr.id, lr.status, lr.started_at, l.id AS lesson_id,
                      l.title, l.category
               FROM learning_records lr
               JOIN lessons l ON l.id = lr.lesson_id
               WHERE lr.learner_id = ? AND lr.status IN ('started', 'submitted')
               ORDER BY lr.started_at DESC LIMIT 3""",
            (user["id"],),
        ).fetchall()
    ]
    pending = [
        dict(row)
        for row in conn.execute(
            """SELECT lr.id, lr.submitted_at, l.title, u.name AS learner_name
               FROM learning_records lr
               JOIN lessons l ON l.id = lr.lesson_id
               JOIN users u ON u.id = lr.learner_id
               WHERE l.author_id = ? AND lr.status = 'submitted'
               ORDER BY lr.submitted_at DESC LIMIT 3""",
            (user["id"],),
        ).fetchall()
    ]
    recommended = [
        lesson_view(conn, row)
        for row in conn.execute(
            """SELECT l.*, u.name AS author_name
               FROM lessons l
               JOIN users u ON u.id = l.author_id
               WHERE l.status = 'published'
                 AND l.author_id != ?
                 AND l.id NOT IN (SELECT lesson_id FROM learning_records WHERE learner_id = ?)
               ORDER BY l.created_at DESC LIMIT 3""",
            (user["id"], user["id"]),
        ).fetchall()
    ]
    my_lessons = [
        lesson_view(conn, row)
        for row in conn.execute(
            """SELECT l.*, u.name AS author_name
               FROM lessons l JOIN users u ON u.id = l.author_id
               WHERE l.author_id = ?
               ORDER BY l.created_at DESC LIMIT 3""",
            (user["id"],),
        ).fetchall()
    ]

    return render(
        "dashboard.html",
        ctx,
        stats={
            "published": published,
            "learned": learned,
            "received": received,
            "badges": len(badges),
        },
        continuing=continuing,
        pending=pending,
        recommended=recommended,
        my_lessons=my_lessons,
        badges=badges,
    )


def page_lessons(conn, ctx, form, query):
    q = q1(query, "q").strip()
    category = q1(query, "category").strip()
    tag = q1(query, "tag").strip()

    sql = """SELECT l.*, u.name AS author_name,
                    (SELECT COUNT(*) FROM learning_records lr
                     WHERE lr.lesson_id = l.id AND lr.status = 'completed') AS completed_count,
                    (SELECT AVG(f.clarity) FROM feedbacks f
                     JOIN learning_records lr ON lr.id = f.learning_id
                     WHERE lr.lesson_id = l.id) AS avg_clarity
             FROM lessons l JOIN users u ON u.id = l.author_id
             WHERE l.status = 'published'"""
    params = []
    if category in CATEGORIES:
        sql += " AND l.category = ?"
        params.append(category)
    if q:
        sql += " AND (l.title LIKE ? OR l.goal LIKE ? OR l.tags LIKE ? OR u.name LIKE ?)"
        like = f"%{q}%"
        params.extend([like, like, like, like])
    if tag:
        sql += " AND l.tags LIKE ?"
        params.append(f"%{tag}%")
    sql += " ORDER BY l.created_at DESC"

    rows = conn.execute(sql, params).fetchall()
    lessons = []
    for row in rows:
        lesson = dict(row)
        lesson["tags_list"] = [t.strip() for t in (lesson.get("tags") or "").split(",") if t.strip()]
        lessons.append(lesson)

    return render(
        "lessons.html",
        ctx,
        lessons=lessons,
        q=q,
        category=category,
        tag=tag,
    )


def page_lesson_detail(conn, ctx, form, query, lesson_id: int):
    lesson = fetch_lesson(conn, lesson_id)
    if not lesson:
        return render("error.html", ctx, status=404, message="这门微课不存在。")

    user = ctx["user"]
    my_learning = None
    feedbacks = []
    if user:
        row = conn.execute(
            "SELECT * FROM learning_records WHERE lesson_id = ? AND learner_id = ?",
            (lesson_id, user["id"]),
        ).fetchone()
        my_learning = dict(row) if row else None
        feedbacks = [
            dict(row)
            for row in conn.execute(
                """SELECT f.*, u.name AS learner_name
                   FROM feedbacks f
                   JOIN learning_records lr ON lr.id = f.learning_id
                   JOIN users u ON u.id = lr.learner_id
                   WHERE lr.lesson_id = ?
                   ORDER BY f.created_at DESC LIMIT 3""",
                (lesson_id,),
            ).fetchall()
        ]

    return render(
        "lesson_detail.html",
        ctx,
        lesson=lesson,
        my_learning=my_learning,
        feedbacks=feedbacks,
        is_author=bool(user and user["id"] == lesson["author_id"]),
    )


def page_lesson_form(conn, ctx, form, query, lesson_id: int | None = None):
    user = ctx["user"]
    if not user:
        return require_login(ctx)

    lesson = None
    if lesson_id is not None:
        lesson = fetch_lesson(conn, lesson_id)
        if not lesson:
            return render("error.html", ctx, status=404, message="这门微课不存在。")
        if lesson["author_id"] != user["id"]:
            return render("error.html", ctx, status=403, message="只能编辑自己发布的微课。")

    if form and form.get("action") == "save":
        if not csrf_ok(ctx, form):
            return render("error.html", ctx, status=400, message="页面已过期，请刷新后重试。")
        data = {
            "title": form.get("title", "").strip(),
            "category": form.get("category", "digital"),
            "tags": normalize_tags(form.get("tags", "")),
            "goal": form.get("goal", "").strip(),
            "steps": form.get("steps", "").strip(),
            "task": form.get("task", "").strip(),
            "evidence": form.get("evidence", "").strip(),
        }
        errors = []
        if len(data["title"]) < 2:
            errors.append("标题至少 2 个字。")
        if data["category"] not in CATEGORIES:
            errors.append("请选择微课类型。")
        if len(data["goal"]) < 5:
            errors.append("学习目标再具体一点。")
        step_lines = [line.strip() for line in data["steps"].splitlines() if line.strip()]
        if not 3 <= len(step_lines) <= 7:
            errors.append("步骤请写 3—7 行，每行一步。")
        if len(data["task"]) < 5:
            errors.append("请写一个学习者要完成的任务。")
        if len(data["evidence"]) < 5:
            errors.append("请写清楚要提交什么证据。")

        if errors:
            ctx["error"] = " ".join(errors)
            return render(
                "lesson_form.html",
                ctx,
                lesson=lesson,
                form_data=data,
                editing=lesson_id is not None,
            )

        if lesson is None:
            cur = conn.execute(
                """INSERT INTO lessons
                   (author_id, title, category, tags, goal, steps, task, evidence)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    user["id"], data["title"], data["category"], data["tags"],
                    data["goal"], data["steps"], data["task"], data["evidence"],
                ),
            )
            new_id = cur.lastrowid
            db.award_badges(conn, user["id"])
            return redirect(f"/lessons/{new_id}?msg=" + quote("微课已发布。"))
        else:
            conn.execute(
                """UPDATE lessons
                   SET title = ?, category = ?, tags = ?, goal = ?, steps = ?,
                       task = ?, evidence = ?, updated_at = CURRENT_TIMESTAMP
                   WHERE id = ?""",
                (
                    data["title"], data["category"], data["tags"], data["goal"],
                    data["steps"], data["task"], data["evidence"], lesson_id,
                ),
            )
            return redirect(f"/lessons/{lesson_id}?msg=" + quote("微课已更新。"))

    form_data = {
        "title": lesson["title"] if lesson else "",
        "category": lesson["category"] if lesson else "digital",
        "tags": lesson["tags"] if lesson else "",
        "goal": lesson["goal"] if lesson else "",
        "steps": lesson["steps"] if lesson else "",
        "task": lesson["task"] if lesson else "",
        "evidence": lesson["evidence"] if lesson else "",
    }
    return render(
        "lesson_form.html",
        ctx,
        lesson=lesson,
        form_data=form_data,
        editing=lesson_id is not None,
    )


def page_start_learning(conn, ctx, form, query, lesson_id: int):
    user = ctx["user"]
    if not user:
        return require_login(ctx)
    if not csrf_ok(ctx, form):
        return render("error.html", ctx, status=400, message="页面已过期，请刷新后重试。")

    lesson = fetch_lesson(conn, lesson_id)
    if not lesson:
        return render("error.html", ctx, status=404, message="这门微课不存在。")
    if lesson["author_id"] == user["id"]:
        return redirect(f"/lessons/{lesson_id}?msg=" + quote("这是你自己发布的微课。"))

    existing = conn.execute(
        "SELECT id FROM learning_records WHERE lesson_id = ? AND learner_id = ?",
        (lesson_id, user["id"]),
    ).fetchone()
    if existing:
        return redirect(f"/learning/{existing['id']}")

    cur = conn.execute(
        "INSERT INTO learning_records (lesson_id, learner_id) VALUES (?, ?)",
        (lesson_id, user["id"]),
    )
    return redirect(f"/learning/{cur.lastrowid}")


def page_learning(conn, ctx, form, query, learning_id: int):
    user = ctx["user"]
    if not user:
        return require_login(ctx)

    row = conn.execute(
        """SELECT lr.*, l.title, l.category, l.goal, l.steps, l.task, l.evidence,
                  l.author_id, u.name AS author_name
           FROM learning_records lr
           JOIN lessons l ON l.id = lr.lesson_id
           JOIN users u ON u.id = l.author_id
           WHERE lr.id = ?""",
        (learning_id,),
    ).fetchone()
    if not row:
        return render("error.html", ctx, status=404, message="学习记录不存在。")
    learning = dict(row)
    if learning["learner_id"] != user["id"]:
        return render("error.html", ctx, status=403, message="只能查看自己的学习记录。")

    learning["steps_list"] = [
        line.strip() for line in (learning.get("steps") or "").splitlines() if line.strip()
    ]
    feedback = conn.execute(
        "SELECT * FROM feedbacks WHERE learning_id = ?", (learning_id,)
    ).fetchone()
    return render(
        "learning.html",
        ctx,
        learning=learning,
        feedback=dict(feedback) if feedback else None,
    )


def page_submit_evidence(conn, ctx, form, query, learning_id: int):
    user = ctx["user"]
    if not user:
        return require_login(ctx)
    if not csrf_ok(ctx, form):
        return render("error.html", ctx, status=400, message="页面已过期，请刷新后重试。")

    row = conn.execute(
        "SELECT * FROM learning_records WHERE id = ? AND learner_id = ?",
        (learning_id, user["id"]),
    ).fetchone()
    if not row:
        return render("error.html", ctx, status=404, message="学习记录不存在。")
    if row["status"] != "started":
        return redirect(f"/learning/{learning_id}?msg=" + quote("这份学习已经提交过了。"))

    evidence = form.get("evidence", "").strip()
    if len(evidence) < 10:
        ctx["error"] = "证据至少写 10 个字，方便老师给出反馈。"
        lesson = conn.execute(
            """SELECT lr.*, l.title, l.category, l.goal, l.steps, l.task, l.evidence,
                      l.author_id, u.name AS author_name
               FROM learning_records lr
               JOIN lessons l ON l.id = lr.lesson_id
               JOIN users u ON u.id = l.author_id
               WHERE lr.id = ?""",
            (learning_id,),
        ).fetchone()
        learning = dict(lesson)
        learning["steps_list"] = [
            line.strip() for line in (learning.get("steps") or "").splitlines() if line.strip()
        ]
        return render("learning.html", ctx, learning=learning, feedback=None)

    conn.execute(
        """UPDATE learning_records
           SET evidence_text = ?, status = 'submitted', submitted_at = ?
           WHERE id = ?""",
        (evidence, auth.now_str(), learning_id),
    )
    return redirect(f"/learning/{learning_id}?msg=" + quote("证据已提交，等待老师反馈。"))


def page_feedback(conn, ctx, form, query, learning_id: int):
    user = ctx["user"]
    if not user:
        return require_login(ctx)

    row = conn.execute(
        """SELECT lr.*, l.title, l.author_id, l.steps, l.task,
                  u.name AS learner_name
           FROM learning_records lr
           JOIN lessons l ON l.id = lr.lesson_id
           JOIN users u ON u.id = lr.learner_id
           WHERE lr.id = ?""",
        (learning_id,),
    ).fetchone()
    if not row:
        return render("error.html", ctx, status=404, message="学习记录不存在。")
    learning = dict(row)
    if learning["author_id"] != user["id"]:
        return render("error.html", ctx, status=403, message="只有微课作者可以反馈。")

    existing = conn.execute(
        "SELECT id FROM feedbacks WHERE learning_id = ?", (learning_id,)
    ).fetchone()

    if form and form.get("action") == "feedback":
        if not csrf_ok(ctx, form):
            return render("error.html", ctx, status=400, message="页面已过期，请刷新后重试。")
        clarity = as_int(form.get("clarity"))
        usability = as_int(form.get("usability"))
        again = as_int(form.get("would_learn_again"))
        if not all(1 <= value <= 5 for value in (clarity, usability, again)):
            ctx["error"] = "三项评分都要在 1—5 之间。"
        else:
            values = (
                clarity, usability, again, form.get("comment", "").strip()[:500],
            )
            if existing:
                conn.execute(
                    """UPDATE feedbacks
                       SET clarity = ?, usability = ?, would_learn_again = ?, comment = ?
                       WHERE id = ?""",
                    values + (existing["id"],),
                )
            else:
                conn.execute(
                    """INSERT INTO feedbacks
                       (learning_id, teacher_id, clarity, usability, would_learn_again, comment)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    (learning_id, user["id"]) + values,
                )
            conn.execute(
                """UPDATE learning_records
                   SET status = 'completed', completed_at = ?
                   WHERE id = ?""",
                (auth.now_str(), learning_id),
            )
            db.award_badges(conn, learning["learner_id"])
            db.award_badges(conn, user["id"])
            return redirect("/portfolio?msg=" + quote("反馈已提交。"))

    return render("feedback.html", ctx, learning=learning, existing=bool(existing))


def page_portfolio(conn, ctx, form, query):
    user = ctx["user"]
    if not user:
        return require_login(ctx)

    my_lessons = [
        lesson_view(conn, row)
        for row in conn.execute(
            """SELECT l.*, u.name AS author_name
               FROM lessons l JOIN users u ON u.id = l.author_id
               WHERE l.author_id = ? ORDER BY l.created_at DESC""",
            (user["id"],),
        ).fetchall()
    ]
    my_learning = [
        dict(row)
        for row in conn.execute(
            """SELECT lr.*, l.title, l.category, u.name AS teacher_name,
                      f.clarity, f.usability, f.would_learn_again, f.comment
               FROM learning_records lr
               JOIN lessons l ON l.id = lr.lesson_id
               JOIN users u ON u.id = l.author_id
               LEFT JOIN feedbacks f ON f.learning_id = lr.id
               WHERE lr.learner_id = ?
               ORDER BY lr.started_at DESC""",
            (user["id"],),
        ).fetchall()
    ]
    badges = badge_list(conn, user["id"])
    avg = conn.execute(
        "SELECT AVG(clarity) AS avg_clarity, COUNT(*) AS n FROM feedbacks WHERE teacher_id = ?",
        (user["id"],),
    ).fetchone()

    return render(
        "portfolio.html",
        ctx,
        my_lessons=my_lessons,
        my_learning=my_learning,
        badges=badges,
        avg_clarity=avg["avg_clarity"],
        feedback_count=avg["n"],
    )


def page_profile(conn, ctx, form, query):
    user = ctx["user"]
    if not user:
        return require_login(ctx)

    if form and form.get("action") == "profile":
        if not csrf_ok(ctx, form):
            return render("error.html", ctx, status=400, message="页面已过期，请刷新后重试。")
        conn.execute(
            "UPDATE users SET teach_tags = ?, learn_tags = ? WHERE id = ?",
            (
                normalize_tags(form.get("teach_tags", "")),
                normalize_tags(form.get("learn_tags", "")),
                user["id"],
            ),
        )
        return redirect("/portfolio?msg=" + quote("资料已更新。"))

    fresh = conn.execute(
        "SELECT id, name, teach_tags, learn_tags FROM users WHERE id = ?",
        (user["id"],),
    ).fetchone()
    return render("profile.html", ctx, profile=dict(fresh))


# ---------------------------------------------------------------------------
# Auth pages
# ---------------------------------------------------------------------------

def page_login(conn, ctx, form, query):
    if ctx["user"]:
        return redirect("/")

    next_url = auth.safe_next(q1(query, "next", "/"))
    if form and form.get("action") == "login":
        course_code = form.get("course_code", "").strip().upper()
        name = form.get("name", "").strip()
        password = form.get("password", "")
        row = conn.execute(
            """SELECT u.*, c.code AS course_code, c.name AS course_name
               FROM users u JOIN courses c ON c.id = u.course_id
               WHERE c.code = ? AND u.name = ?""",
            (course_code, name),
        ).fetchone()
        if not row or not auth.verify_password(password, row["password_hash"]):
            ctx["error"] = "课程码、姓名或密码不正确。"
        else:
            token, _ = auth.create_session(conn, row["id"])
            return redirect(next_url, [("Set-Cookie", auth.cookie_header(token))])

    return render("login.html", ctx, next_url=next_url, form_data=form)


def page_register(conn, ctx, form, query):
    if ctx["user"]:
        return redirect("/")

    if form and form.get("action") == "register":
        course_code = form.get("course_code", "").strip().upper()
        name = form.get("name", "").strip()
        password = form.get("password", "")
        confirm = form.get("confirm", "")
        teach = normalize_tags(form.get("teach_tags", ""))
        learn = normalize_tags(form.get("learn_tags", ""))
        course = conn.execute("SELECT * FROM courses WHERE code = ?", (course_code,)).fetchone()

        if not course:
            ctx["error"] = "课程码不存在，请向老师确认。"
        elif len(name) < 2 or len(name) > 20:
            ctx["error"] = "姓名请填 2—20 个字。"
        elif len(password) < 6:
            ctx["error"] = "密码至少 6 位。"
        elif password != confirm:
            ctx["error"] = "两次输入的密码不一致。"
        else:
            try:
                cur = conn.execute(
                    """INSERT INTO users
                       (course_id, name, password_hash, teach_tags, learn_tags)
                       VALUES (?, ?, ?, ?, ?)""",
                    (course["id"], name, auth.hash_password(password), teach, learn),
                )
            except Exception:
                ctx["error"] = "这个课程里已经有同名用户，换一个名字试试。"
            else:
                return redirect("/login?msg=" + quote("账号已创建，请登录。"))

    return render("register.html", ctx, form_data=form)


def page_logout(conn, ctx, form, query):
    if not ctx["user"]:
        return redirect("/login")
    if form.get("action") == "logout" and csrf_ok(ctx, form):
        auth.delete_session(conn, ctx["user"]["session_token"])
    return redirect("/login?msg=" + quote("已退出。"), [("Set-Cookie", auth.clear_cookie_header())])


# ---------------------------------------------------------------------------
# Router / WSGI
# ---------------------------------------------------------------------------

def serve_static(path: str):
    relative = path[len("/static/"):]
    target = (STATIC_DIR / relative).resolve()
    try:
        target.relative_to(STATIC_DIR.resolve())
    except ValueError:
        return 404, [("Content-Type", "text/plain; charset=utf-8")], b"Not found"
    if not target.is_file():
        return 404, [("Content-Type", "text/plain; charset=utf-8")], b"Not found"
    content_type = mimetypes.guess_type(str(target))[0] or "application/octet-stream"
    if content_type.startswith("text/"):
        content_type += "; charset=utf-8"
    return 200, [("Content-Type", content_type)], target.read_bytes()


def dispatch(conn, ctx, method: str, path: str, form: dict, query: dict):
    if path == "/":
        return page_dashboard(conn, ctx, form, query)
    if path == "/login":
        return page_login(conn, ctx, form, query)
    if path == "/register":
        return page_register(conn, ctx, form, query)
    if path == "/logout" and method == "POST":
        return page_logout(conn, ctx, form, query)
    if path == "/lessons":
        return page_lessons(conn, ctx, form, query)
    if path == "/lessons/new":
        if method == "POST":
            return page_lesson_form(conn, ctx, form, query, None)
        return page_lesson_form(conn, ctx, form, query, None)
    if path == "/portfolio":
        return page_portfolio(conn, ctx, form, query)
    if path == "/profile":
        return page_profile(conn, ctx, form, query)

    match = re.fullmatch(r"/lessons/(\d+)", path)
    if match:
        lesson_id = int(match.group(1))
        if method == "POST":
            return page_lesson_form(conn, ctx, form, query, lesson_id)
        return page_lesson_detail(conn, ctx, form, query, lesson_id)

    match = re.fullmatch(r"/lessons/(\d+)/edit", path)
    if match:
        lesson_id = int(match.group(1))
        return page_lesson_form(conn, ctx, form, query, lesson_id)

    match = re.fullmatch(r"/lessons/(\d+)/start", path)
    if match and method == "POST":
        return page_start_learning(conn, ctx, form, query, int(match.group(1)))

    match = re.fullmatch(r"/learning/(\d+)", path)
    if match:
        return page_learning(conn, ctx, form, query, int(match.group(1)))

    match = re.fullmatch(r"/learning/(\d+)/submit", path)
    if match and method == "POST":
        return page_submit_evidence(conn, ctx, form, query, int(match.group(1)))

    match = re.fullmatch(r"/learning/(\d+)/feedback", path)
    if match:
        return page_feedback(conn, ctx, form, query, int(match.group(1)))

    return render("error.html", ctx, status=404, message="页面不存在。")


def app(environ, start_response):
    path = environ.get("PATH_INFO", "/") or "/"
    method = environ.get("REQUEST_METHOD", "GET").upper()
    query = parse_qs(environ.get("QUERY_STRING", ""), keep_blank_values=True)

    if path.startswith("/static/"):
        status, headers, body = serve_static(path)
        start_response(f"{status} {status_phrase(status)}", headers)
        return [body]

    form = parse_form(environ) if method == "POST" else {}
    try:
        with db.db() as conn:
            ctx = make_ctx(conn, environ, path, query)
            status, headers, body = dispatch(conn, ctx, method, path, form, query)
    except Exception:
        traceback.print_exc()
        status, headers, body = 500, [("Content-Type", "text/html; charset=utf-8")], (
            "<h1>500</h1><p>服务器出了点问题，请返回上一页重试。</p>"
        ).encode("utf-8")

    start_response(f"{status} {status_phrase(status)}", headers)
    return [body]


class ThreadingWSGIServer(ThreadingMixIn, WSGIServer):
    daemon_threads = True


class QuietHandler(WSGIRequestHandler):
    def log_message(self, format, *args):
        # Windowed builds have no console; keep request logs silent.
        pass


def open_app_window(url: str):
    """Open a chromeless Edge app window so the build feels like desktop software."""
    candidates = []
    for env_name in ("PROGRAMFILES(X86)", "PROGRAMFILES", "LOCALAPPDATA"):
        base = os.environ.get(env_name)
        if base:
            candidates.append(Path(base) / "Microsoft" / "Edge" / "Application" / "msedge.exe")
    edge = next((path for path in candidates if path.exists()), None)
    if not edge:
        return None
    profile = Path(sys.executable).resolve().parent / "data" / "edge-profile"
    profile.mkdir(parents=True, exist_ok=True)
    try:
        return subprocess.Popen(
            [
                str(edge),
                f"--app={url}",
                "--window-size=1280,900",
                f"--user-data-dir={profile}",
                "--no-first-run",
                "--no-default-browser-check",
                "--disable-features=msEdgeSidebarV2",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except OSError:
        return None


def _port_in_use(host: str, port: int) -> bool:
    """Return True if something is already listening on host:port."""
    import socket

    probe = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    probe.settimeout(0.4)
    try:
        return probe.connect_ex((host, port)) == 0
    finally:
        probe.close()


def _open_browser(url: str) -> None:
    """Open url in a real browser window, reliable from a frozen PyInstaller exe.

    webbrowser.open() silently does nothing when the exe is launched by
    double-clicking in Explorer on some Windows setups. os.startfile() goes
    straight to ShellExecute and is the dependable path here.
    """
    startfile = getattr(os, "startfile", None)
    if startfile is not None:
        try:
            startfile(url)
            if sys.stdout:
                print("browser opened via os.startfile")
            return
        except Exception as exc:
            if sys.stdout:
                print(f"os.startfile failed: {exc!r}")

    # Last-resort fallback: launch a known browser in a normal window.
    # (Edge's --app mode renders blank on this machine, so never use --app.)
    for env_name in ("PROGRAMFILES(X86)", "PROGRAMFILES", "LOCALAPPDATA"):
        base = os.environ.get(env_name)
        if not base:
            continue
        for rel in (
            ("Microsoft", "Edge", "Application", "msedge.exe"),
            ("Google", "Chrome", "Application", "chrome.exe"),
        ):
            exe = Path(base).joinpath(*rel)
            if exe.exists():
                try:
                    subprocess.Popen([str(exe), url])
                    if sys.stdout:
                        print(f"browser opened via {exe.name}")
                    return
                except Exception as exc:
                    if sys.stdout:
                        print(f"browser launch failed: {exc!r}")

    try:
        webbrowser.open(url)
        if sys.stdout:
            print("browser opened via webbrowser fallback")
    except Exception as exc:
        if sys.stdout:
            print(f"webbrowser fallback failed: {exc!r}")


def main():
    host, port = "127.0.0.1", 8000
    url = f"http://{host}:{port}"

    # A second double-click must not crash on "address already in use".
    # If a SkillBridge instance is already serving, just open the browser.
    if _port_in_use(host, port):
        if sys.stdout:
            print("=" * 56)
            print("  SkillBridge 已在运行，正在为你打开浏览器...")
            print(f"  如果浏览器没有弹出，请手动访问：{url}")
            print("=" * 56)
            sys.stdout.flush()
        _open_browser(url)
        time.sleep(3)
        return

    db.init_db()
    if sys.stdout:
        print("=" * 56)
        print("  SkillBridge 微课互学系统 · 启动成功")
        print("=" * 56)
        print(f"  浏览器地址：{url}")
        print("  演示课程码：BRIDGE2026    演示账号：小李 / 123456")
        print("  界面在浏览器中显示；关闭本窗口即可退出程序。")
        print("=" * 56)
        sys.stdout.flush()

    server = make_server(
        host,
        port,
        app,
        server_class=ThreadingWSGIServer,
        handler_class=QuietHandler,
    )
    threading.Thread(target=server.serve_forever, daemon=True).start()
    time.sleep(0.35)

    # Open the system default browser. Edge's --app window renders blank on
    # some Windows setups, so the default browser is the reliable choice.
    _open_browser(url)

    # Keep the local server alive until the user closes the window / Ctrl+C.
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass

    server.shutdown()
    server.server_close()


if __name__ == "__main__":
    main()
