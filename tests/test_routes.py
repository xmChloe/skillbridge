import json
import re
from io import BytesIO
from urllib.parse import urlencode

import pytest
from wsgiref.util import setup_testing_defaults

from skillbridge import db
from skillbridge.app import app

CSRF_RE = re.compile(r'name="csrf" value="([^"]+)"')
PNG_BYTES = b"\x89PNG\r\n\x1a\n" + b"\x00" * 48


class Client:
    def __init__(self):
        self.cookie = ""

    def request(self, path, method="GET", data=None, json_body=None, multipart=None, headers=None):
        environ = {}
        setup_testing_defaults(environ)
        environ["REQUEST_METHOD"] = method
        if "?" in path:
            path, query_string = path.split("?", 1)
        else:
            query_string = ""
        environ["PATH_INFO"] = path
        environ["QUERY_STRING"] = query_string

        if json_body is not None:
            body = json.dumps(json_body).encode("utf-8")
            environ["CONTENT_TYPE"] = "application/json"
        elif multipart is not None:
            boundary = "----SkillBridgeTestBoundary"
            parts = []
            for key, val in multipart.get("fields", {}).items():
                parts.append(
                    f"--{boundary}\r\n"
                    f'Content-Disposition: form-data; name="{key}"\r\n\r\n'
                    f"{val}\r\n".encode("utf-8")
                )
            for key, file_info in multipart.get("files", {}).items():
                fname, raw = file_info
                parts.append(
                    f"--{boundary}\r\n"
                    f'Content-Disposition: form-data; name="{key}"; filename="{fname}"\r\n'
                    f"Content-Type: application/octet-stream\r\n\r\n".encode("utf-8")
                    + raw
                    + b"\r\n"
                )
            parts.append(f"--{boundary}--\r\n".encode("utf-8"))
            body = b"".join(parts)
            environ["CONTENT_TYPE"] = f"multipart/form-data; boundary={boundary}"
        else:
            body = urlencode(data or {}).encode("utf-8")
            environ["CONTENT_TYPE"] = "application/x-www-form-urlencoded"

        environ["wsgi.input"] = BytesIO(body)
        environ["CONTENT_LENGTH"] = str(len(body))
        if self.cookie:
            environ["HTTP_COOKIE"] = self.cookie
        for k, v in (headers or {}).items():
            environ["HTTP_" + k.upper().replace("-", "_")] = v

        captured = {}

        def start_response(status, resp_headers, exc_info=None):
            captured["status"] = status
            captured["headers"] = resp_headers

        chunks = app(environ, start_response)
        body_bytes = b"".join(chunks)
        resp_headers = captured["headers"]
        for key, value in resp_headers:
            if key.lower() == "set-cookie":
                self.cookie = value.split(";", 1)[0]
        return int(captured["status"].split()[0]), resp_headers, body_bytes.decode("utf-8", "replace")

    def login(self, name="小李", password="123456"):
        status, _, _ = self.request(
            "/login",
            "POST",
            {"action": "login", "course_code": "BRIDGE2026", "name": name, "password": password},
        )
        assert status == 303
        return self


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "route-test.db")
    monkeypatch.setattr(db, "UPLOAD_DIR", tmp_path / "uploads")
    db.init_db()
    return Client()


def extract_csrf(html):
    match = CSRF_RE.search(html)
    assert match, "page should contain a CSRF token"
    return match.group(1)


def test_anonymous_can_browse_play_card_and_heatmap(client):
    status, _, body = client.request("/")
    assert status == 200
    assert "示例演练" in body
    assert "手机预约医院挂号" in body

    status, _, body = client.request("/?category=campus&q=捆绑")
    assert status == 200
    assert "流氓捆绑" in body
    assert "滚筒洗衣机" not in body

    status, _, body = client.request("/?category=office")
    assert status == 200
    assert "电脑办公入门" in body
    assert "手机预约医院挂号" not in body

    status, _, body = client.request("/?category=appliance&q=Hi3861")
    assert status == 200
    assert "鸿蒙 Hi3861" in body

    for path in ("/drills/1/play", "/drills/1/card", "/drills/1/heatmap"):
        s, _, html = client.request(path)
        assert s == 200
        assert "手机预约医院挂号" in html

    # Ensure inline JSON inside <script> is not HTML-escaped (would cause JS SyntaxError)
    _, _, play_html = client.request("/drills/1/play")
    assert 'var MODE = "guided";' in play_html
    assert "&#34;" not in play_html.split("<script>", 1)[-1]
    assert 'src="/static/demos/hospital_1.svg"' in play_html

    # Heatmap must honestly report 0 clicks before any real run
    s, _, heat_html = client.request("/drills/1/heatmap")
    assert s == 200
    assert "当前尚无真实点击记录" in heat_html


def test_anonymous_sandbox_run_records_real_clicks_and_updates_heatmap(client):
    status, _, raw = client.request("/api/runs/start", "POST", json_body={"drill_id": 1, "mode": "exam"})
    assert status == 200
    run_id = json.loads(raw)["run_id"]

    with db.db() as conn:
        steps = conn.execute(
            "SELECT * FROM drill_steps WHERE drill_id = 1 ORDER BY step_order ASC"
        ).fetchall()

    # Step 1: trigger red trap first, then blank miss, then hit green target
    status, _, raw = client.request(
        f"/api/runs/{run_id}/click", "POST", json_body={"step_id": steps[0]["id"], "x": 0.4, "y": 0.2}
    )
    assert status == 200
    trap_res = json.loads(raw)
    assert trap_res["outcome"] == "trap"
    assert trap_res["trap_label"] == "假VIP挂号广告"

    status, _, raw = client.request(
        f"/api/runs/{run_id}/click", "POST", json_body={"step_id": steps[0]["id"], "x": 0.9, "y": 0.5}
    )
    assert json.loads(raw)["outcome"] == "miss"

    for s in steps:
        cx = s["target_x"] + s["target_w"] / 2.0
        cy = s["target_y"] + s["target_h"] / 2.0
        st, _, raw = client.request(
            f"/api/runs/{run_id}/click", "POST", json_body={"step_id": s["id"], "x": cx, "y": cy}
        )
        assert st == 200
        assert json.loads(raw)["outcome"] == "hit"

    status, _, raw = client.request(
        f"/api/runs/{run_id}/complete", "POST", json_body={"hint_uses": 0, "duration_sec": 18}
    )
    assert status == 200
    done = json.loads(raw)["run"]
    assert done["passed"] is True
    assert done["trap_hits"] == 1
    assert done["miss_clicks"] == 1

    status, _, raw = client.request("/api/drills/1/heatmap")
    assert status == 200
    hm = json.loads(raw)["heatmap"]
    assert hm["stats"]["total_runs"] == 1
    assert hm["stats"]["exam_pass_rate"] == 100.0
    assert hm["stats"]["trap_clicks"] == 1
    assert len(hm["steps"][0]["points"]) == 3


def test_protected_creator_pages_require_login(client):
    for path in ("/studio", "/drills/new"):
        status, headers, _ = client.request(path)
        assert status == 303
        assert dict(headers)["Location"].startswith("/login?next=")


def test_register_and_login_flow(client):
    # Bad course code fails
    status, _, body = client.request(
        "/register",
        "POST",
        {
            "action": "register",
            "course_code": "WRONG",
            "name": "新同学",
            "password": "password123",
            "confirm": "password123",
        },
    )
    assert status == 200
    assert "课程码不存在" in body

    # Valid registration redirects to login without setting session cookie
    status, headers, _ = client.request(
        "/register",
        "POST",
        {
            "action": "register",
            "course_code": "BRIDGE2026",
            "name": "新同学",
            "password": "password123",
            "confirm": "password123",
        },
    )
    assert status == 303
    assert dict(headers)["Location"].startswith("/login?msg=")
    assert client.cookie == ""


def test_create_drill_with_bilibili_and_csrf_403_guard(client):
    client.login()
    _, _, editor_html = client.request("/drills/new")
    assert "&#34;" not in editor_html.split("<script>", 1)[-1]
    token = extract_csrf(editor_html)

    steps_payload = json.dumps(
        [
            {
                "title": "第 1 步：点击自定义按钮",
                "instruction": "请点击下方自定义选项。",
                "image_path": "/static/demos/installer_1.svg",
                "target_x": 0.72,
                "target_y": 0.80,
                "target_w": 0.22,
                "target_h": 0.10,
                "success_msg": "点对了！",
                "hint_text": "右下角。",
                "traps": [
                    {
                        "x": 0.24,
                        "y": 0.44,
                        "w": 0.52,
                        "h": 0.16,
                        "label": "捆绑按钮",
                        "warning": "别点极速安装！",
                    }
                ],
            }
        ],
        ensure_ascii=False,
    )

    # Missing CSRF must return 403 per AC-01
    status, _, _ = client.request(
        "/drills/new",
        "POST",
        {
            "action": "save",
            "title": "无CSRF测试",
            "category": "campus",
            "summary": "测试安全拦截逻辑。",
            "steps_json": steps_payload,
        },
    )
    assert status == 403

    # Invalid Bilibili link rejected
    status, _, body = client.request(
        "/drills/new",
        "POST",
        {
            "action": "save",
            "csrf": token,
            "title": "外链校验测试",
            "category": "campus",
            "summary": "校验非法视频外链不会被接受。",
            "bilibili_url": "https://evil.example/watch?v=123",
            "steps_json": steps_payload,
        },
    )
    assert status == 200
    assert "仅支持 B 站" in body

    # Valid creation with Bilibili URL
    status, headers, _ = client.request(
        "/drills/new",
        "POST",
        {
            "action": "save",
            "csrf": token,
            "title": "校园选课系统避坑演练",
            "category": "campus",
            "audience": "大一新生",
            "summary": "提前在模拟界面练一遍选课与确认提交，避开退课误触。",
            "tags": "选课,校园",
            "bilibili_url": "https://www.bilibili.com/video/BV1xx411c7mD?p=1&t=45",
            "steps_json": steps_payload,
        },
    )
    assert status == 303
    loc = dict(headers)["Location"]
    assert "/drills/" in loc and "/play" in loc

    status, _, play_html = client.request(loc.split("?", 1)[0])
    assert status == 200
    assert "校园选课系统避坑演练" in play_html
    assert "BV1xx411c7mD" in play_html
    assert "player.bilibili.com/player.html" in play_html


def test_non_author_cannot_edit_or_delete_drill(client):
    client.login(name="王阿姨")
    status, _, _ = client.request("/drills/1/edit")
    assert status == 403

    _, _, studio_html = client.request("/studio")
    token = extract_csrf(studio_html)
    status, _, _ = client.request("/drills/1/delete", "POST", {"csrf": token})
    assert status == 403


def test_secure_image_upload_and_path_traversal_blocked(client):
    # Unauthenticated upload -> 401
    status, _, _ = client.request(
        "/api/upload",
        "POST",
        multipart={"files": {"image": ("shot.png", PNG_BYTES)}},
    )
    assert status == 401

    client.login()
    _, _, html = client.request("/drills/new")
    token = extract_csrf(html)

    # Missing CSRF -> 403
    status, _, _ = client.request(
        "/api/upload",
        "POST",
        multipart={"files": {"image": ("shot.png", PNG_BYTES)}},
    )
    assert status == 403

    # SVG rejected -> 400
    status, _, raw = client.request(
        "/api/upload",
        "POST",
        multipart={"fields": {"csrf": token}, "files": {"image": ("xss.svg", b"<svg></svg>")}},
    )
    assert status == 400
    assert "SVG" in json.loads(raw)["error"]

    # Valid PNG accepted & served with nosniff
    status, _, raw = client.request(
        "/api/upload",
        "POST",
        multipart={"fields": {"csrf": token}, "files": {"image": ("shot.png", PNG_BYTES)}},
    )
    assert status == 200
    url = json.loads(raw)["url"]
    assert url.startswith("/uploads/") and url.endswith(".png")

    s, hdrs, _ = client.request(url)
    assert s == 200
    assert dict(hdrs).get("X-Content-Type-Options") == "nosniff"

    # Path traversal blocked (Python 3.8 safe relative_to)
    s, _, _ = client.request("/static/../app.py")
    assert s == 404
    s, _, _ = client.request("/uploads/../route-test.db")
    assert s == 404


def test_step_tips_co_creation_and_idempotent_voting(client):
    client.login()
    _, _, play_html = client.request("/drills/1/play")
    token = extract_csrf(play_html)

    with db.db() as conn:
        step_id = conn.execute(
            "SELECT id FROM drill_steps WHERE drill_id = 1 AND step_order = 1"
        ).fetchone()["id"]

    status, _, _ = client.request(
        "/drills/1/tips",
        "POST",
        {
            "csrf": token,
            "step_id": str(step_id),
            "device_tag": "小米手机",
            "content": "小米浏览器打开时建议关闭底部推荐卡片，避免误点。",
        },
    )
    assert status == 303

    with db.db() as conn:
        tip = conn.execute(
            "SELECT id, helpful_count, is_sample FROM step_tips WHERE device_tag = '小米手机'"
        ).fetchone()
    assert tip is not None
    assert tip["is_sample"] == 0
    assert tip["helpful_count"] == 0

    # Vote twice -> must increment only once
    for _ in range(2):
        st, _, _ = client.request(f"/tips/{tip['id']}/vote", "POST", {"csrf": token})
        assert st == 303

    with db.db() as conn:
        count = conn.execute(
            "SELECT helpful_count FROM step_tips WHERE id = ?", (tip["id"],)
        ).fetchone()["helpful_count"]
    assert count == 1


def test_author_can_edit_and_delete_own_drill_and_logout_checks_csrf(client):
    client.login()
    _, _, edit_html = client.request("/drills/1/edit")
    token = extract_csrf(edit_html)

    updated_steps = json.dumps(
        [
            {
                "title": "第 1 步：更新后的步骤",
                "instruction": "更新后的操作指引内容。",
                "image_path": "/static/demos/hospital_1.svg",
                "target_x": 0.05,
                "target_y": 0.86,
                "target_w": 0.30,
                "target_h": 0.10,
                "success_msg": "点对了！",
                "hint_text": "左下角。",
                "traps": [],
            }
        ],
        ensure_ascii=False,
    )
    status, headers, _ = client.request(
        "/drills/1/edit",
        "POST",
        {
            "action": "save",
            "csrf": token,
            "title": "【示例】更新后的挂号演练",
            "category": "phone",
            "audience": "长辈",
            "summary": "更新后的演练说明内容，验证编辑功能正常。",
            "steps_json": updated_steps,
        },
    )
    assert status == 303
    assert "/drills/1/play" in dict(headers)["Location"]

    # Delete own drill
    status, headers, _ = client.request("/drills/1/delete", "POST", {"csrf": token})
    assert status == 303
    assert dict(headers)["Location"].startswith("/studio")
    status, _, _ = client.request("/drills/1/play")
    assert status == 404

    # Static SVG serving works with image/svg+xml
    status, hdrs, svg_body = client.request("/static/demos/washer_1.svg")
    assert status == 200
    assert dict(hdrs)["Content-Type"] == "image/svg+xml"
    assert "<svg" in svg_body

    # Logout without CSRF -> 403; with CSRF -> 303
    status, _, _ = client.request("/logout", "POST", {"action": "logout"})
    assert status == 403
    status, headers, _ = client.request("/logout", "POST", {"action": "logout", "csrf": token})
    assert status == 303
    assert dict(headers)["Location"].startswith("/?msg=")


def test_pwa_manifest_service_worker_and_touch_editor(client):
    status, hdrs, raw = client.request("/manifest.webmanifest")
    assert status == 200
    assert "application/manifest+json" in dict(hdrs)["Content-Type"]
    manifest = json.loads(raw)
    assert manifest["display"] == "standalone"
    assert manifest["start_url"] == "/"

    status, hdrs, sw_body = client.request("/sw.js")
    assert status == 200
    assert "javascript" in dict(hdrs)["Content-Type"]
    assert dict(hdrs).get("Service-Worker-Allowed") == "/"
    assert "caches.open" in sw_body

    status, _, home_html = client.request("/")
    assert status == 200
    assert 'rel="manifest"' in home_html
    assert 'navigator.serviceWorker.register("/sw.js")' in home_html

    client.login()
    status, _, editor_html = client.request("/drills/new")
    assert status == 200
    assert "pointerdown" in editor_html


