# -*- coding: utf-8 -*-
"""SkillBridge 2.0 零风险操作模拟演练台 · WSGI app."""

from __future__ import annotations

import json
import mimetypes
import os
import re
import secrets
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
from markupsafe import Markup

from . import auth, db, media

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
def _tojson_safe(value) -> Markup:
    encoded = (
        json.dumps(value, ensure_ascii=False)
        .replace("&", "\\u0026")
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
    )
    return Markup(encoded)


env.filters["tojson_safe"] = _tojson_safe

CATEGORIES = {
    "phone": "手机日常",
    "office": "电脑办公入门",
    "appliance": "硬件与设备面板",
    "campus": "AI 与前沿软件",
}
BUILTIN_BACKDROPS = [
    ("/static/demos/office_1.svg", "示例底图：电脑桌面入门"),
    ("/static/demos/office_2.svg", "示例底图：文档编辑与保存"),
    ("/static/demos/office_3.svg", "示例底图：另存为文件夹"),
    ("/static/demos/ai_tool_1.svg", "示例底图：AI 控制台密钥入口"),
    ("/static/demos/ai_tool_2.svg", "示例底图：复制访问密钥"),
    ("/static/demos/ai_tool_3.svg", "示例底图：本机环境变量配置"),
    ("/static/demos/hi3861_1.svg", "示例底图：Hi3861 热点 2.4GHz 设置"),
    ("/static/demos/hi3861_2.svg", "示例底图：IoTDA MQTT 1883 端口"),
    ("/static/demos/hi3861_3.svg", "示例底图：Hi3861 开发板 NFC 线圈"),
    ("/static/demos/hi3861_4.svg", "示例底图：Hi3861 烧录复位按键"),
    ("/static/demos/hospital_1.svg", "示例底图：医院公众号首页"),
    ("/static/demos/hospital_2.svg", "示例底图：就医服务大厅"),
    ("/static/demos/hospital_3.svg", "示例底图：挂号确认页"),
    ("/static/demos/wechat_1.svg", "示例底图：微信聊天页"),
    ("/static/demos/wechat_2.svg", "示例底图：微信加号面板"),
    ("/static/demos/wechat_3.svg", "示例底图：微信位置选择"),
    ("/static/demos/washer_1.svg", "示例底图：洗衣机面板（未开机）"),
    ("/static/demos/washer_2.svg", "示例底图：洗衣机面板（已开机）"),
    ("/static/demos/washer_3.svg", "示例底图：洗衣机已选标准洗"),
    ("/static/demos/installer_1.svg", "示例底图：软件安装首页"),
    ("/static/demos/installer_2.svg", "示例底图：自定义安装选项"),
    ("/static/demos/installer_3.svg", "示例底图：纯净安装确认"),
]
env.globals.update(CATEGORIES=CATEGORIES, BUILTIN_BACKDROPS=BUILTIN_BACKDROPS)


# ---------------------------------------------------------------------------
# HTTP helpers
# ---------------------------------------------------------------------------

def render(template: str, ctx: dict, status: int = 200, **kwargs):
    context = dict(ctx)
    context.update(kwargs)
    context["CATEGORIES"] = CATEGORIES
    context["BUILTIN_BACKDROPS"] = BUILTIN_BACKDROPS
    html = env.get_template(template).render(**context)
    return status, [("Content-Type", "text/html; charset=utf-8")], html.encode("utf-8")


def json_response(payload: dict, status: int = 200):
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    return status, [("Content-Type", "application/json; charset=utf-8")], body


def redirect(location: str, extra_headers=None):
    headers = [("Location", location)]
    if extra_headers:
        headers.extend(extra_headers)
    return 303, headers, b""


def parse_form(environ) -> dict:
    ct = (environ.get("CONTENT_TYPE") or "").lower()
    if "application/json" in ct or "multipart/form-data" in ct:
        return {}
    try:
        length = int(environ.get("CONTENT_LENGTH") or 0)
    except ValueError:
        length = 0
    if length <= 0 or length > 2_000_000:
        return {}
    raw = environ["wsgi.input"].read(length)
    data = parse_qs(raw.decode("utf-8", errors="replace"), keep_blank_values=True)
    return {key: values[0] for key, values in data.items()}


def parse_json_body(environ) -> dict:
    try:
        length = int(environ.get("CONTENT_LENGTH") or 0)
    except ValueError:
        length = 0
    if length <= 0 or length > 2_000_000:
        return {}
    raw = environ["wsgi.input"].read(length)
    try:
        parsed = json.loads(raw.decode("utf-8", errors="replace"))
        return parsed if isinstance(parsed, dict) else {}
    except ValueError:
        return {}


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


def as_int(value, default: int = 0) -> int:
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
                  u.id, u.name, u.bio, u.is_sample,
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


def csrf_ok(ctx: dict, form: dict, environ=None) -> bool:
    if not ctx["user"]:
        return False
    token = form.get("csrf", "") if form else ""
    if not token and environ is not None:
        token = environ.get("HTTP_X_CSRF_TOKEN", "")
    return bool(token) and token == ctx["user"]["csrf_token"]


# ---------------------------------------------------------------------------
# Data helpers
# ---------------------------------------------------------------------------

def fetch_drill_full(conn, drill_id: int, user_id=None):
    row = conn.execute(
        """SELECT d.*, u.name AS author_name, u.is_sample AS author_is_sample
           FROM drills d
           JOIN users u ON u.id = d.author_id
           WHERE d.id = ?""",
        (drill_id,),
    ).fetchone()
    if not row:
        return None
    drill = dict(row)
    drill["tags_list"] = [t.strip() for t in (drill.get("tags") or "").split(",") if t.strip()]
    if drill["bilibili_bvid"]:
        parsed = media.parse_bilibili(
            f"https://www.bilibili.com/video/{drill['bilibili_bvid']}?p={drill['bilibili_p']}&t={drill['bilibili_t']}"
        )
        drill["bilibili_embed"] = parsed["embed_url"]
        drill["bilibili_watch"] = parsed["watch_url"]
    else:
        drill["bilibili_embed"] = ""
        drill["bilibili_watch"] = ""

    steps = []
    step_rows = conn.execute(
        "SELECT * FROM drill_steps WHERE drill_id = ? ORDER BY step_order ASC",
        (drill_id,),
    ).fetchall()
    for sr in step_rows:
        step = dict(sr)
        step["traps"] = media.parse_traps_json(step.get("traps_json", "[]"))
        steps.append(step)
    drill["steps"] = steps
    drill["step_count"] = len(steps)
    drill["trap_count"] = sum(len(s["traps"]) for s in steps)

    tips = [
        dict(tr)
        for tr in conn.execute(
            """SELECT t.*, u.name AS author_name, s.step_order, s.title AS step_title
               FROM step_tips t
               JOIN users u ON u.id = t.author_id
               JOIN drill_steps s ON s.id = t.step_id
               WHERE t.drill_id = ?
               ORDER BY t.helpful_count DESC, t.id DESC""",
            (drill_id,),
        ).fetchall()
    ]
    voted_ids = set()
    if user_id:
        voted_ids = {
            r["tip_id"]
            for r in conn.execute(
                "SELECT tip_id FROM tip_votes WHERE user_id = ?", (user_id,)
            ).fetchall()
        }
    for tip in tips:
        tip["voted"] = tip["id"] in voted_ids
    drill["tips"] = tips
    drill["stats"] = db.get_drill_stats(conn, drill_id)
    return drill


def safe_image_path(raw: str) -> str:
    value = (raw or "").strip()
    if value.startswith("/static/demos/") or value.startswith("/uploads/"):
        if ".." not in value and "\\" not in value:
            return value
    return ""


# ---------------------------------------------------------------------------
# Public Pages (No login needed to browse, practice, view cards, or inspect heatmaps)
# ---------------------------------------------------------------------------

def page_home(conn, ctx, form, query):
    q = q1(query, "q").strip()
    category = q1(query, "category").strip()

    sql = """SELECT d.*, u.name AS author_name,
                    (SELECT COUNT(*) FROM drill_steps s WHERE s.drill_id = d.id) AS step_count
             FROM drills d
             JOIN users u ON u.id = d.author_id
             WHERE 1=1"""
    params = []
    if category in CATEGORIES:
        sql += " AND d.category = ?"
        params.append(category)
    if q:
        sql += " AND (d.title LIKE ? OR d.summary LIKE ? OR d.tags LIKE ? OR d.audience LIKE ? OR u.name LIKE ?)"
        like = f"%{q}%"
        params.extend([like, like, like, like, like])
    sql += " ORDER BY d.is_sample ASC, d.created_at DESC, d.id ASC"

    drills = []
    for row in conn.execute(sql, params).fetchall():
        item = dict(row)
        item["tags_list"] = [t.strip() for t in (item.get("tags") or "").split(",") if t.strip()]
        step_rows = conn.execute(
            "SELECT image_path, traps_json FROM drill_steps WHERE drill_id = ? ORDER BY step_order ASC",
            (item["id"],),
        ).fetchall()
        item["cover"] = step_rows[0]["image_path"] if step_rows else "/static/demos/hospital_1.svg"
        item["trap_count"] = sum(
            len(media.parse_traps_json(sr["traps_json"])) for sr in step_rows
        )
        item["stats"] = db.get_drill_stats(conn, item["id"])
        drills.append(item)

    totals = conn.execute(
        """SELECT (SELECT COUNT(*) FROM drills) AS drill_count,
                  (SELECT COUNT(*) FROM practice_runs WHERE completed_at IS NOT NULL) AS real_runs,
                  (SELECT COUNT(*) FROM click_events) AS real_clicks,
                  (SELECT COUNT(*) FROM click_events WHERE outcome = 'trap') AS traps_caught"""
    ).fetchone()

    return render(
        "home.html",
        ctx,
        drills=drills,
        q=q,
        category=category,
        totals=dict(totals),
    )


def page_drill_play(conn, ctx, form, query, drill_id: int):
    user_id = ctx["user"]["id"] if ctx["user"] else None
    drill = fetch_drill_full(conn, drill_id, user_id=user_id)
    if not drill:
        return render("error.html", ctx, status=404, message="这个演练包不存在。")

    initial_mode = q1(query, "mode", "guided")
    if initial_mode not in ("guided", "exam"):
        initial_mode = "guided"
    care_mode = q1(query, "care") == "1"

    return render(
        "play.html",
        ctx,
        drill=drill,
        initial_mode=initial_mode,
        care_mode=care_mode,
        is_author=bool(ctx["user"] and ctx["user"]["id"] == drill["author_id"]),
    )


def page_drill_card(conn, ctx, form, query, drill_id: int):
    user_id = ctx["user"]["id"] if ctx["user"] else None
    drill = fetch_drill_full(conn, drill_id, user_id=user_id)
    if not drill:
        return render("error.html", ctx, status=404, message="这个演练包不存在。")
    return render("card.html", ctx, drill=drill)


def page_drill_heatmap(conn, ctx, form, query, drill_id: int):
    user_id = ctx["user"]["id"] if ctx["user"] else None
    drill = fetch_drill_full(conn, drill_id, user_id=user_id)
    if not drill:
        return render("error.html", ctx, status=404, message="这个演练包不存在。")
    report = db.get_drill_heatmap(conn, drill_id)
    return render("heatmap.html", ctx, drill=drill, report=report)


# ---------------------------------------------------------------------------
# Authenticated Creator Studio & Hotspot Editor
# ---------------------------------------------------------------------------

def page_studio(conn, ctx, form, query):
    user = ctx["user"]
    if not user:
        return require_login(ctx)

    my_drills = []
    for row in conn.execute(
        """SELECT d.*,
                  (SELECT COUNT(*) FROM drill_steps s WHERE s.drill_id = d.id) AS step_count
           FROM drills d
           WHERE d.author_id = ?
           ORDER BY d.updated_at DESC, d.id DESC""",
        (user["id"],),
    ).fetchall():
        item = dict(row)
        item["stats"] = db.get_drill_stats(conn, item["id"])
        my_drills.append(item)

    my_runs = [
        dict(row)
        for row in conn.execute(
            """SELECT r.*, d.title AS drill_title, d.category
               FROM practice_runs r
               JOIN drills d ON d.id = r.drill_id
               WHERE r.user_id = ? AND r.completed_at IS NOT NULL
               ORDER BY r.completed_at DESC LIMIT 12""",
            (user["id"],),
        ).fetchall()
    ]

    return render("studio.html", ctx, my_drills=my_drills, my_runs=my_runs)


def _validate_and_parse_steps(raw_steps_json: str) -> tuple:
    try:
        raw_steps = json.loads(raw_steps_json or "[]")
    except ValueError:
        return [], ["步骤数据格式有误，请重新保存。"]
    if not isinstance(raw_steps, list) or not (1 <= len(raw_steps) <= 10):
        return [], ["每个演练包需要包含 1—10 个操作步骤。"]

    cleaned = []
    errors = []
    for idx, item in enumerate(raw_steps, start=1):
        if not isinstance(item, dict):
            errors.append(f"第 {idx} 步数据无效。")
            continue
        title = str(item.get("title", "")).strip()[:80] or f"第 {idx} 步"
        instruction = str(item.get("instruction", "")).strip()[:300]
        if len(instruction) < 3:
            errors.append(f"第 {idx} 步的操作指引至少填写 3 个字。")
        image_path = safe_image_path(str(item.get("image_path", "")))
        if not image_path:
            errors.append(f"第 {idx} 步需要上传截图或选择一张示例底图。")
        rect = media.normalize_rect(
            item.get("target_x", 0.3),
            item.get("target_y", 0.4),
            item.get("target_w", 0.3),
            item.get("target_h", 0.12),
        )
        traps = media.parse_traps_json(item.get("traps", []))
        success_msg = (
            str(item.get("success_msg", "")).strip()[:160] or "点对了，进入下一步！"
        )
        hint_text = str(item.get("hint_text", "")).strip()[:160]
        cleaned.append(
            {
                "step_order": idx,
                "title": title,
                "instruction": instruction,
                "image_path": image_path,
                "target_x": rect["x"],
                "target_y": rect["y"],
                "target_w": rect["w"],
                "target_h": rect["h"],
                "success_msg": success_msg,
                "hint_text": hint_text,
                "traps": traps,
            }
        )
    return cleaned, errors


def page_drill_editor(conn, ctx, form, query, drill_id=None, environ=None):
    user = ctx["user"]
    if not user:
        return require_login(ctx)

    drill = None
    if drill_id is not None:
        drill = fetch_drill_full(conn, drill_id, user_id=user["id"])
        if not drill:
            return render("error.html", ctx, status=404, message="这个演练包不存在。")
        if drill["author_id"] != user["id"]:
            return render("error.html", ctx, status=403, message="只能编辑自己创建的演练包。")

    if form and form.get("action") == "save":
        if not csrf_ok(ctx, form, environ):
            return render("error.html", ctx, status=403, message="安全校验未通过（CSRF 失效），请刷新后重试。")

        title = form.get("title", "").strip()[:80]
        category = form.get("category", "phone").strip()
        audience = form.get("audience", "").strip()[:40] or "长辈 / 新手"
        summary = form.get("summary", "").strip()[:300]
        tags = normalize_tags(form.get("tags", ""))
        bili_raw = form.get("bilibili_url", "").strip()
        bili = media.parse_bilibili(bili_raw)
        steps, step_errors = _validate_and_parse_steps(form.get("steps_json", "[]"))

        errors = []
        if len(title) < 2:
            errors.append("演练标题至少 2 个字。")
        if category not in CATEGORIES:
            errors.append("请选择正确的场景分类。")
        if len(summary) < 5:
            errors.append("简介至少写 5 个字，说明这套演练解决什么实际问题。")
        if not bili["valid"]:
            errors.append(bili["error"])
        errors.extend(step_errors)

        form_data = {
            "title": title,
            "category": category,
            "audience": audience,
            "summary": summary,
            "tags": tags,
            "bilibili_url": bili_raw,
            "steps": steps if steps else [],
        }

        if errors:
            ctx["error"] = " ".join(errors)
            return render(
                "editor.html",
                ctx,
                drill=drill,
                form_data=form_data,
                editing=drill is not None,
            )

        if drill is None:
            cur = conn.execute(
                """INSERT INTO drills
                   (author_id, title, category, audience, summary, tags,
                    bilibili_url, bilibili_bvid, bilibili_p, bilibili_t, is_sample)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0)""",
                (
                    user["id"],
                    title,
                    category,
                    audience,
                    summary,
                    tags,
                    bili["watch_url"],
                    bili["bvid"],
                    bili["p"],
                    bili["t"],
                ),
            )
            target_drill_id = cur.lastrowid
            msg = "演练包已发布，现在就能零风险模拟演练！"
        else:
            target_drill_id = drill["id"]
            conn.execute(
                """UPDATE drills
                   SET title = ?, category = ?, audience = ?, summary = ?, tags = ?,
                       bilibili_url = ?, bilibili_bvid = ?, bilibili_p = ?, bilibili_t = ?,
                       updated_at = CURRENT_TIMESTAMP
                   WHERE id = ?""",
                (
                    title,
                    category,
                    audience,
                    summary,
                    tags,
                    bili["watch_url"],
                    bili["bvid"],
                    bili["p"],
                    bili["t"],
                    target_drill_id,
                ),
            )
            conn.execute("DELETE FROM drill_steps WHERE drill_id = ?", (target_drill_id,))
            msg = "演练包已更新。"

        for step in steps:
            conn.execute(
                """INSERT INTO drill_steps
                   (drill_id, step_order, title, instruction, image_path,
                    target_x, target_y, target_w, target_h, success_msg, hint_text, traps_json)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    target_drill_id,
                    step["step_order"],
                    step["title"],
                    step["instruction"],
                    step["image_path"],
                    step["target_x"],
                    step["target_y"],
                    step["target_w"],
                    step["target_h"],
                    step["success_msg"],
                    step["hint_text"],
                    json.dumps(step["traps"], ensure_ascii=False),
                ),
            )
        return redirect(f"/drills/{target_drill_id}/play?msg=" + quote(msg))

    if drill:
        initial_steps = [
            {
                "title": s["title"],
                "instruction": s["instruction"],
                "image_path": s["image_path"],
                "target_x": s["target_x"],
                "target_y": s["target_y"],
                "target_w": s["target_w"],
                "target_h": s["target_h"],
                "success_msg": s["success_msg"],
                "hint_text": s["hint_text"],
                "traps": s["traps"],
            }
            for s in drill["steps"]
        ]
        form_data = {
            "title": drill["title"],
            "category": drill["category"],
            "audience": drill["audience"],
            "summary": drill["summary"],
            "tags": drill["tags"],
            "bilibili_url": drill["bilibili_url"],
            "steps": initial_steps,
        }
    else:
        form_data = {
            "title": "",
            "category": "phone",
            "audience": "长辈 / 新手",
            "summary": "",
            "tags": "",
            "bilibili_url": "",
            "steps": [
                {
                    "title": "第 1 步：找到正确按钮",
                    "instruction": "请上传一张真实截图（或先用内置示例底图），在图上拖动画出绿色正确区域与红色陷阱区域。",
                    "image_path": "/static/demos/hospital_1.svg",
                    "target_x": 0.05,
                    "target_y": 0.86,
                    "target_w": 0.30,
                    "target_h": 0.10,
                    "success_msg": "点对了，进入下一步！",
                    "hint_text": "留意页面下方的正规入口。",
                    "traps": [],
                }
            ],
        }

    return render(
        "editor.html",
        ctx,
        drill=drill,
        form_data=form_data,
        editing=drill is not None,
    )


def page_delete_drill(conn, ctx, form, query, drill_id: int, environ=None):
    user = ctx["user"]
    if not user:
        return require_login(ctx)
    if not csrf_ok(ctx, form, environ):
        return render("error.html", ctx, status=403, message="安全校验未通过（CSRF 失效），请刷新后重试。")
    row = conn.execute("SELECT author_id FROM drills WHERE id = ?", (drill_id,)).fetchone()
    if not row:
        return render("error.html", ctx, status=404, message="演练包不存在。")
    if row["author_id"] != user["id"]:
        return render("error.html", ctx, status=403, message="只能删除自己创建的演练包。")
    conn.execute("DELETE FROM drills WHERE id = ?", (drill_id,))
    return redirect("/studio?msg=" + quote("演练包已删除。"))


def page_add_tip(conn, ctx, form, query, drill_id: int, environ=None):
    user = ctx["user"]
    if not user:
        return require_login(ctx)
    if not csrf_ok(ctx, form, environ):
        return render("error.html", ctx, status=403, message="安全校验未通过（CSRF 失效），请刷新后重试。")

    step_id = as_int(form.get("step_id"))
    device_tag = form.get("device_tag", "").strip()[:24] or "通用"
    content = form.get("content", "").strip()[:260]
    step = conn.execute(
        "SELECT id FROM drill_steps WHERE id = ? AND drill_id = ?", (step_id, drill_id)
    ).fetchone()
    if not step:
        return redirect(f"/drills/{drill_id}/play?msg=" + quote("请选择正确的步骤。"))
    if len(content) < 4:
        return redirect(f"/drills/{drill_id}/play?msg=" + quote("避坑贴士至少写 4 个字。"))

    conn.execute(
        """INSERT INTO step_tips (drill_id, step_id, author_id, device_tag, content, is_sample)
           VALUES (?, ?, ?, ?, ?, 0)""",
        (drill_id, step_id, user["id"], device_tag, content),
    )
    return redirect(f"/drills/{drill_id}/play?msg=" + quote("已为该步骤补充避坑贴士，感谢共创！"))


def page_vote_tip(conn, ctx, form, query, tip_id: int, environ=None):
    user = ctx["user"]
    if not user:
        return require_login(ctx)
    if not csrf_ok(ctx, form, environ):
        return render("error.html", ctx, status=403, message="安全校验未通过（CSRF 失效），请刷新后重试。")

    tip = conn.execute("SELECT id, drill_id FROM step_tips WHERE id = ?", (tip_id,)).fetchone()
    if not tip:
        return render("error.html", ctx, status=404, message="贴士不存在。")

    cur = conn.execute(
        "INSERT OR IGNORE INTO tip_votes (tip_id, user_id) VALUES (?, ?)",
        (tip_id, user["id"]),
    )
    if cur.rowcount:
        conn.execute(
            "UPDATE step_tips SET helpful_count = helpful_count + 1 WHERE id = ?",
            (tip_id,),
        )
        msg = "已标记“帮到我了”！"
    else:
        msg = "你已经为这条贴士点过赞了。"
    return redirect(f"/drills/{tip['drill_id']}/play?msg=" + quote(msg))


# ---------------------------------------------------------------------------
# JSON APIs (Interactive simulator + secure image upload + heatmap data)
# ---------------------------------------------------------------------------

def api_start_run(conn, ctx, environ):
    data = parse_json_body(environ)
    drill_id = as_int(data.get("drill_id"))
    mode = data.get("mode", "guided")
    if mode not in ("guided", "exam"):
        mode = "guided"

    step_count = conn.execute(
        "SELECT COUNT(*) AS n FROM drill_steps WHERE drill_id = ?", (drill_id,)
    ).fetchone()["n"]
    if step_count <= 0:
        return json_response({"ok": False, "error": "演练包不存在或无步骤"}, status=404)

    user_id = ctx["user"]["id"] if ctx["user"] else None
    cur = conn.execute(
        """INSERT INTO practice_runs (drill_id, user_id, mode, total_steps)
           VALUES (?, ?, ?, ?)""",
        (drill_id, user_id, mode, step_count),
    )
    return json_response(
        {"ok": True, "run_id": cur.lastrowid, "drill_id": drill_id, "mode": mode, "total_steps": step_count}
    )


def api_record_click(conn, ctx, environ, run_id: int):
    data = parse_json_body(environ)
    run = conn.execute("SELECT * FROM practice_runs WHERE id = ?", (run_id,)).fetchone()
    if not run:
        return json_response({"ok": False, "error": "演练会话不存在"}, status=404)

    step_id = as_int(data.get("step_id"))
    step = conn.execute(
        "SELECT * FROM drill_steps WHERE id = ? AND drill_id = ?",
        (step_id, run["drill_id"]),
    ).fetchone()
    if not step:
        return json_response({"ok": False, "error": "步骤不存在"}, status=404)

    x = media.clamp01(data.get("x"), 0.5)
    y = media.clamp01(data.get("y"), 0.5)
    result = media.evaluate_click(dict(step), x, y)

    conn.execute(
        """INSERT INTO click_events (run_id, drill_id, step_id, x, y, outcome, trap_label)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (run_id, run["drill_id"], step_id, x, y, result["outcome"], result["trap_label"]),
    )

    if result["outcome"] == "trap":
        conn.execute(
            "UPDATE practice_runs SET trap_hits = trap_hits + 1 WHERE id = ?", (run_id,)
        )
    elif result["outcome"] == "miss":
        conn.execute(
            "UPDATE practice_runs SET miss_clicks = miss_clicks + 1 WHERE id = ?", (run_id,)
        )
    elif result["outcome"] == "hit":
        conn.execute(
            """UPDATE practice_runs
               SET completed_steps = CASE
                   WHEN completed_steps < ? THEN ?
                   ELSE completed_steps
               END
               WHERE id = ?""",
            (step["step_order"], step["step_order"], run_id),
        )

    payload = {
        "ok": True,
        "outcome": result["outcome"],
        "message": result["message"],
        "trap_label": result["trap_label"],
        "direction": result["direction"],
    }
    if result["outcome"] == "hit":
        payload["target"] = {
            "x": step["target_x"],
            "y": step["target_y"],
            "w": step["target_w"],
            "h": step["target_h"],
        }
    return json_response(payload)


def api_complete_run(conn, ctx, environ, run_id: int):
    data = parse_json_body(environ)
    run = conn.execute("SELECT * FROM practice_runs WHERE id = ?", (run_id,)).fetchone()
    if not run:
        return json_response({"ok": False, "error": "演练会话不存在"}, status=404)

    hint_uses = max(0, as_int(data.get("hint_uses"), 0))
    duration_sec = max(1, min(as_int(data.get("duration_sec"), 1), 3600))
    completed_steps = run["completed_steps"]
    passed = 1 if completed_steps >= run["total_steps"] else 0

    conn.execute(
        """UPDATE practice_runs
           SET hint_uses = ?, duration_sec = ?, passed = ?, completed_at = ?
           WHERE id = ?""",
        (hint_uses, duration_sec, passed, auth.now_str(), run_id),
    )
    fresh = conn.execute("SELECT * FROM practice_runs WHERE id = ?", (run_id,)).fetchone()
    return json_response(
        {
            "ok": True,
            "run": {
                "id": fresh["id"],
                "mode": fresh["mode"],
                "total_steps": fresh["total_steps"],
                "completed_steps": fresh["completed_steps"],
                "trap_hits": fresh["trap_hits"],
                "miss_clicks": fresh["miss_clicks"],
                "hint_uses": fresh["hint_uses"],
                "passed": bool(fresh["passed"]),
                "duration_sec": fresh["duration_sec"],
            },
        }
    )


def api_upload_image(conn, ctx, environ):
    if not ctx["user"]:
        return json_response({"ok": False, "error": "请先登录后再上传截图。"}, status=401)
    fields, files = media.parse_multipart(environ)
    if not csrf_ok(ctx, fields, environ):
        return json_response({"ok": False, "error": "安全校验未通过（CSRF 失效）。"}, status=403)

    file_item = files.get("image")
    if not file_item:
        return json_response({"ok": False, "error": "请选择要上传的图片文件。"}, status=400)

    ok, ext, err = media.validate_image_upload(file_item["filename"], file_item["data"])
    if not ok:
        return json_response({"ok": False, "error": err}, status=400)

    db.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    safe_name = f"{secrets.token_hex(12)}{ext}"
    target = db.UPLOAD_DIR / safe_name
    target.write_bytes(file_item["data"])
    return json_response({"ok": True, "url": f"/uploads/{safe_name}"})


def api_heatmap(conn, ctx, drill_id: int):
    exists = conn.execute("SELECT id FROM drills WHERE id = ?", (drill_id,)).fetchone()
    if not exists:
        return json_response({"ok": False, "error": "演练包不存在"}, status=404)
    return json_response({"ok": True, "heatmap": db.get_drill_heatmap(conn, drill_id)})


# ---------------------------------------------------------------------------
# Auth pages
# ---------------------------------------------------------------------------

def page_login(conn, ctx, form, query):
    if ctx["user"]:
        return redirect("/studio")

    next_url = auth.safe_next(q1(query, "next", "/studio"))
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
        return redirect("/studio")

    if form and form.get("action") == "register":
        course_code = form.get("course_code", "").strip().upper()
        name = form.get("name", "").strip()
        password = form.get("password", "")
        confirm = form.get("confirm", "")
        bio = form.get("bio", "").strip()[:120]
        course = conn.execute("SELECT * FROM courses WHERE code = ?", (course_code,)).fetchone()

        if not course:
            ctx["error"] = "课程码不存在，请核对空间码（本地示例空间码为 BRIDGE2026）。"
        elif len(name) < 2 or len(name) > 20:
            ctx["error"] = "姓名请填 2—20 个字。"
        elif len(password) < 6:
            ctx["error"] = "密码至少 6 位。"
        elif password != confirm:
            ctx["error"] = "两次输入的密码不一致。"
        else:
            try:
                conn.execute(
                    """INSERT INTO users (course_id, name, password_hash, bio, is_sample)
                       VALUES (?, ?, ?, ?, 0)""",
                    (course["id"], name, auth.hash_password(password), bio),
                )
            except Exception:
                ctx["error"] = "这个空间里已经有同名用户，换一个名字试试。"
            else:
                return redirect("/login?msg=" + quote("账号已创建，请登录。"))

    return render("register.html", ctx, form_data=form)


def page_logout(conn, ctx, form, query, environ=None):
    if not ctx["user"]:
        return redirect("/")
    if not (form.get("action") == "logout" and csrf_ok(ctx, form, environ)):
        return render("error.html", ctx, status=403, message="安全校验未通过（CSRF 失效）。")
    auth.delete_session(conn, ctx["user"]["session_token"])
    return redirect("/?msg=" + quote("已退出登录。"), [("Set-Cookie", auth.clear_cookie_header())])


# ---------------------------------------------------------------------------
# Static / uploads serving (Python 3.8 safe relative_to)
# ---------------------------------------------------------------------------

def _serve_from_dir(base_dir: Path, relative: str, extra_headers=None):
    target = (base_dir / relative).resolve()
    try:
        target.relative_to(base_dir.resolve())
    except ValueError:
        return 404, [("Content-Type", "text/plain; charset=utf-8")], b"Not found"
    if not target.is_file():
        return 404, [("Content-Type", "text/plain; charset=utf-8")], b"Not found"
    content_type = mimetypes.guess_type(str(target))[0] or "application/octet-stream"
    if str(target).lower().endswith(".svg"):
        content_type = "image/svg+xml"
    elif content_type.startswith("text/"):
        content_type += "; charset=utf-8"
    headers = [("Content-Type", content_type)]
    if extra_headers:
        headers.extend(extra_headers)
    return 200, headers, target.read_bytes()


def serve_static(path: str):
    return _serve_from_dir(STATIC_DIR, path[len("/static/"):])


def serve_upload(path: str):
    return _serve_from_dir(
        db.UPLOAD_DIR,
        path[len("/uploads/"):],
        extra_headers=[("X-Content-Type-Options", "nosniff")],
    )


# ---------------------------------------------------------------------------
# Router / WSGI
# ---------------------------------------------------------------------------

def dispatch(conn, ctx, method: str, path: str, form: dict, query: dict, environ):
    if path in ("/", "/drills"):
        return page_home(conn, ctx, form, query)
    if path == "/studio":
        return page_studio(conn, ctx, form, query)
    if path == "/login":
        return page_login(conn, ctx, form, query)
    if path == "/register":
        return page_register(conn, ctx, form, query)
    if path == "/logout" and method == "POST":
        return page_logout(conn, ctx, form, query, environ)
    if path == "/drills/new":
        return page_drill_editor(conn, ctx, form, query, None, environ)

    # JSON APIs
    if path == "/api/runs/start" and method == "POST":
        return api_start_run(conn, ctx, environ)
    if path == "/api/upload" and method == "POST":
        return api_upload_image(conn, ctx, environ)

    match = re.fullmatch(r"/api/runs/(\d+)/click", path)
    if match and method == "POST":
        return api_record_click(conn, ctx, environ, int(match.group(1)))

    match = re.fullmatch(r"/api/runs/(\d+)/complete", path)
    if match and method == "POST":
        return api_complete_run(conn, ctx, environ, int(match.group(1)))

    match = re.fullmatch(r"/api/drills/(\d+)/heatmap", path)
    if match and method == "GET":
        return api_heatmap(conn, ctx, int(match.group(1)))

    # Drill pages
    match = re.fullmatch(r"/drills/(\d+)(?:/play)?", path)
    if match and method == "GET":
        return page_drill_play(conn, ctx, form, query, int(match.group(1)))

    match = re.fullmatch(r"/drills/(\d+)/card", path)
    if match and method == "GET":
        return page_drill_card(conn, ctx, form, query, int(match.group(1)))

    match = re.fullmatch(r"/drills/(\d+)/heatmap", path)
    if match and method == "GET":
        return page_drill_heatmap(conn, ctx, form, query, int(match.group(1)))

    match = re.fullmatch(r"/drills/(\d+)/edit", path)
    if match:
        return page_drill_editor(conn, ctx, form, query, int(match.group(1)), environ)

    match = re.fullmatch(r"/drills/(\d+)/delete", path)
    if match and method == "POST":
        return page_delete_drill(conn, ctx, form, query, int(match.group(1)), environ)

    match = re.fullmatch(r"/drills/(\d+)/tips", path)
    if match and method == "POST":
        return page_add_tip(conn, ctx, form, query, int(match.group(1)), environ)

    match = re.fullmatch(r"/tips/(\d+)/vote", path)
    if match and method == "POST":
        return page_vote_tip(conn, ctx, form, query, int(match.group(1)), environ)

    return render("error.html", ctx, status=404, message="页面不存在。")


def app(environ, start_response):
    path = environ.get("PATH_INFO", "/") or "/"
    method = environ.get("REQUEST_METHOD", "GET").upper()
    query = parse_qs(environ.get("QUERY_STRING", ""), keep_blank_values=True)

    if path == "/manifest.webmanifest":
        status, _, body = _serve_from_dir(STATIC_DIR, "manifest.webmanifest")
        headers = [("Content-Type", "application/manifest+json; charset=utf-8")]
        start_response(f"{status} {status_phrase(status)}", headers)
        return [body]

    if path == "/sw.js":
        status, _, body = _serve_from_dir(STATIC_DIR, "sw.js")
        headers = [
            ("Content-Type", "application/javascript; charset=utf-8"),
            ("Service-Worker-Allowed", "/"),
            ("Cache-Control", "no-cache"),
        ]
        start_response(f"{status} {status_phrase(status)}", headers)
        return [body]

    if path.startswith("/static/"):
        status, headers, body = serve_static(path)
        start_response(f"{status} {status_phrase(status)}", headers)
        return [body]

    if path.startswith("/uploads/"):
        status, headers, body = serve_upload(path)
        start_response(f"{status} {status_phrase(status)}", headers)
        return [body]

    form = parse_form(environ) if method == "POST" else {}
    try:
        with db.db() as conn:
            ctx = make_ctx(conn, environ, path, query)
            status, headers, body = dispatch(conn, ctx, method, path, form, query, environ)
    except Exception:
        traceback.print_exc()
        status, headers, body = 500, [("Content-Type", "text/html; charset=utf-8")], (
            "<h1>500</h1><p>服务器出了点问题，请返回上一页重试。</p>"
        ).encode("utf-8")

    start_response(f"{status} {status_phrase(status)}", headers)
    return [body]


# ---------------------------------------------------------------------------
# Local server & portable launcher
# ---------------------------------------------------------------------------

class ThreadingWSGIServer(ThreadingMixIn, WSGIServer):
    daemon_threads = True


class QuietHandler(WSGIRequestHandler):
    def log_message(self, format, *args):
        pass


def _port_in_use(host: str, port: int) -> bool:
    import socket

    probe = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    probe.settimeout(0.4)
    try:
        return probe.connect_ex((host, port)) == 0
    finally:
        probe.close()


def _is_skillbridge_running(host: str, port: int) -> bool:
    """Verify whether the service listening on host:port is actually SkillBridge."""
    from urllib.request import urlopen

    try:
        with urlopen(f"http://{host}:{port}/manifest.webmanifest", timeout=1.0) as resp:
            return resp.status == 200 and b"SkillBridge" in resp.read(512)
    except Exception:
        return False


def _pick_available_port(host: str, preferred: int = 8000) -> int:
    for candidate in range(preferred, preferred + 20):
        if not _port_in_use(host, candidate):
            return candidate
    return preferred


def _open_browser(url: str) -> None:
    """Open url in the user's default browser (Windows ShellExecute first)."""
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

    try:
        if webbrowser.open(url):
            if sys.stdout:
                print("browser opened via webbrowser")
            return
    except Exception as exc:
        if sys.stdout:
            print(f"webbrowser failed: {exc!r}")

    candidates = []
    for env_name in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
        base = os.environ.get(env_name)
        if not base:
            continue
        for rel in (
            ("Microsoft", "Edge", "Application", "msedge.exe"),
            ("Google", "Chrome", "Application", "chrome.exe"),
            ("Quark", "Application", "quark.exe"),
        ):
            exe = Path(base).joinpath(*rel)
            if exe.exists() and exe not in candidates:
                candidates.append(exe)

    for exe in candidates:
        try:
            subprocess.Popen([str(exe), url])
            if sys.stdout:
                print(f"browser opened via {exe.name}")
            return
        except Exception as exc:
            if sys.stdout:
                print(f"browser launch failed ({exe.name}): {exc!r}")


def _detect_lan_ip() -> str:
    import socket

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("10.255.255.255", 1))
        return sock.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        sock.close()


def main():
    headless = (os.environ.get("SKILLBRIDGE_HEADLESS") == "1") or (
        bool(os.environ.get("PORT")) and os.name != "nt"
    )
    lan_mode = (
        ("--lan" in sys.argv)
        or (os.environ.get("SKILLBRIDGE_LAN") == "1")
        or headless
    )
    host = "0.0.0.0" if lan_mode else os.environ.get("SKILLBRIDGE_HOST", "127.0.0.1")
    port = int(os.environ.get("SKILLBRIDGE_PORT") or os.environ.get("PORT") or "8000")
    probe_host = "127.0.0.1"

    if not headless and _port_in_use(probe_host, port):
        if _is_skillbridge_running(probe_host, port):
            existing_url = f"http://{probe_host}:{port}"
            if sys.stdout:
                print("=" * 60)
                print("  SkillBridge 已在后台运行，正在为你打开浏览器...")
                print(f"  页面地址：{existing_url}")
                print("  （若浏览器已在后台，请切换浏览器查看；几秒后自动关闭此提示窗）")
                print("=" * 60)
                sys.stdout.flush()
            _open_browser(existing_url)
            time.sleep(5)
            return
        port = _pick_available_port(probe_host, port + 1)

    local_url = f"http://{probe_host}:{port}"

    db.init_db()
    if sys.stdout:
        print("=" * 60)
        print("  SkillBridge 技能桥 · 启动成功")
        print("=" * 60)
        print(f"  本机访问：{local_url}（演练全程免登录）")
        if lan_mode or host == "0.0.0.0":
            lan_ip = _detect_lan_ip()
            print(f"  手机/平板同 Wi-Fi 访问地址：http://{lan_ip}:{port}")
        else:
            print("  提示：需要让家人用手机/平板连同 Wi-Fi 练习时，可运行 python run.py --lan")
        print("  示例创作账号：小李 / 123456    示例空间码：BRIDGE2026")
        print("  关闭本窗口即可退出程序。")
        print("=" * 60)
        sys.stdout.flush()

    server = make_server(
        host,
        port,
        app,
        server_class=ThreadingWSGIServer,
        handler_class=QuietHandler,
    )
    threading.Thread(target=server.serve_forever, daemon=True).start()
    if not headless:
        time.sleep(0.35)
        _open_browser(local_url)

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass

    server.shutdown()
    server.server_close()


if __name__ == "__main__":
    main()
