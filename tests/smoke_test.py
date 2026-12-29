# -*- coding: utf-8 -*-
"""HTTP end-to-end smoke test against a running `python run.py` server (SkillBridge 2.0)."""

from __future__ import annotations

import json
import re
import sys
from http.cookiejar import CookieJar
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import (
    HTTPCookieProcessor,
    ProxyHandler,
    Request,
    build_opener,
)

BASE = "http://127.0.0.1:8000"
jar = CookieJar()
opener = build_opener(ProxyHandler({}), HTTPCookieProcessor(jar))


def request(path: str, data=None, json_body=None):
    headers = {}
    if json_body is not None:
        body = json.dumps(json_body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    elif data is not None:
        body = urlencode(data).encode("utf-8")
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    else:
        body = None
    req = Request(BASE + path, data=body, headers=headers)
    try:
        resp = opener.open(req, timeout=10)
        return resp.status, resp.geturl(), resp.read().decode("utf-8", "replace")
    except HTTPError as exc:
        return exc.code, exc.geturl(), exc.read().decode("utf-8", "replace")


def csrf(html: str) -> str:
    match = re.search(r'name="csrf" value="([^"]+)"', html)
    if not match:
        raise AssertionError("CSRF token not found")
    return match.group(1)


def check(label: str, condition: bool, detail: str = ""):
    if not condition:
        print(f"FAIL {label} {detail}")
        sys.exit(1)
    print(f"ok   {label}")


def main():
    status, _, html = request("/")
    check("GET / (anonymous home)", status == 200 and "示例演练" in html and "手机预约医院挂号" in html)

    status, _, html = request("/drills/1/play")
    check("GET /drills/1/play", status == 200 and "手机预约医院挂号" in html)

    status, _, html = request("/drills/1/card")
    check("GET /drills/1/card", status == 200 and "精简步骤速查卡" in html)

    status, _, html = request("/drills/1/heatmap")
    check("GET /drills/1/heatmap", status == 200 and "真实误点热力图" in html)

    # Interactive simulator run
    status, _, raw = request("/api/runs/start", json_body={"drill_id": 1, "mode": "guided"})
    run_data = json.loads(raw)
    check("POST /api/runs/start", status == 200 and run_data.get("ok"))
    run_id = run_data["run_id"]

    status, _, raw = request(f"/api/runs/{run_id}/click", json_body={"step_id": 1, "x": 0.4, "y": 0.2})
    check("POST click trap intercepted", status == 200 and json.loads(raw)["outcome"] == "trap")

    status, _, raw = request(f"/api/runs/{run_id}/click", json_body={"step_id": 1, "x": 0.15, "y": 0.90})
    check("POST click target hit", status == 200 and json.loads(raw)["outcome"] == "hit")

    status, _, raw = request(f"/api/runs/{run_id}/complete", json_body={"hint_uses": 0, "duration_sec": 12})
    check("POST complete run", status == 200 and json.loads(raw)["ok"])

    # Auth + Studio + Tip co-creation
    status, _, html = request("/login")
    check("GET /login", status == 200 and "创作者登录" in html)

    status, url, html = request(
        "/login",
        {"action": "login", "course_code": "BRIDGE2026", "name": "小李", "password": "123456"},
    )
    check("POST /login", status == 200 and "你好，小李" in html, url)

    status, _, html = request("/drills/new")
    check("GET /drills/new", status == 200 and "可视化热区制作台" in html)

    status, _, html = request("/drills/1/play")
    token = csrf(html)
    status, url, html = request(
        "/drills/1/tips",
        {"csrf": token, "step_id": "1", "device_tag": "安卓通用", "content": "冒烟测试贴士：底部菜单在屏幕最下面。"},
    )
    check("POST /drills/1/tips", status == 200 and "感谢共创" in html, url)

    status, url, html = request("/logout", {"csrf": csrf(html), "action": "logout"})
    check("POST /logout", status == 200 and "已退出登录" in html, url)

    print("\nALL V2 SMOKE TESTS PASSED")


if __name__ == "__main__":
    main()
