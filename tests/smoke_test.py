# -*- coding: utf-8 -*-
"""HTTP smoke test against a running `python run.py` server."""

from __future__ import annotations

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


def request(path: str, data: dict | None = None):
    body = urlencode(data).encode("utf-8") if data is not None else None
    req = Request(
        BASE + path,
        data=body,
        headers={"Content-Type": "application/x-www-form-urlencoded"} if data is not None else {},
    )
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
    status, _, html = request("/login")
    check("GET /login", status == 200 and "登录课程" in html)

    status, url, html = request(
        "/login",
        {
            "action": "login",
            "course_code": "BRIDGE2026",
            "name": "小李",
            "password": "123456",
        },
    )
    check("POST /login", status == 200 and "你好，小李" in html, url)

    status, _, html = request("/lessons")
    check("GET /lessons", status == 200 and "课程广场" in html and "红烧肉" in html)

    status, _, html = request("/lessons/1")
    check("GET /lessons/1", status == 200 and "微信发送实时位置" in html)

    status, _, html = request("/learning/3/feedback")
    check("GET feedback page", status == 200 and "林琳 学完了" in html)
    token = csrf(html)

    status, url, html = request(
        "/learning/3/feedback",
        {
            "csrf": token,
            "action": "feedback",
            "clarity": "5",
            "usability": "4",
            "would_learn_again": "5",
            "comment": "步骤很清楚，下一次可以试试用视频演示。",
        },
    )
    check("POST feedback", status == 200 and "反馈已提交" in html and "我的徽章" in html, url)

    status, _, html = request("/lessons/3")
    check("GET /lessons/3", status == 200 and "木工入门" in html)
    token = csrf(html)

    status, url, html = request("/lessons/3/start", {"csrf": token})
    check("POST start learning", status == 200 and "学习中" in html, url)

    status, _, html = request(url.replace(BASE, ""))
    token = csrf(html)
    status, url2, html2 = request(
        url.replace(BASE, "").rstrip("/") + "/submit",
        {
            "csrf": token,
            "evidence": "完成了划线练习，发现凳腿长度最容易量错。",
        },
    )
    check("POST submit evidence", status == 200 and "等待 陈伯 反馈" in html2, url2)

    status, _, html = request("/lessons/new")
    check("GET /lessons/new", status == 200 and "发布微课" in html)
    token = csrf(html)
    status, url, html = request(
        "/lessons/new",
        {
            "csrf": token,
            "action": "save",
            "title": "手机防诈：识别一条可疑短信",
            "category": "digital",
            "tags": "防诈,短信,手机",
            "goal": "学完后，能说出三条识别可疑短信的判断标准。",
            "steps": "看发件人号码\n看链接是否陌生\n看是否催你转账\n拿不准就问家人",
            "task": "找一条可疑短信，按三条标准判断并写下理由。",
            "evidence": "一条可疑短信截图 + 三句话判断理由。",
        },
    )
    check("POST create lesson", status == 200 and "手机防诈" in html, url)

    status, _, html = request("/portfolio")
    check("GET /portfolio", status == 200 and "我的徽章" in html and "教学相长" in html)

    status, url, html = request("/profile")
    check("GET /profile", status == 200 and "我能教" in html)
    token = csrf(html)
    status, url, html = request(
        "/profile",
        {
            "csrf": token,
            "action": "profile",
            "teach_tags": "微信, 拍照, 手机基础",
            "learn_tags": "红烧肉, 缝纫, 木工",
        },
    )
    check("POST /profile", status == 200 and "资料已更新" in html, url)

    status, url, html = request("/logout", {"csrf": csrf(html), "action": "logout"})
    check("POST /logout", status == 200 and "登录课程" in html, url)

    print("\nALL SMOKE TESTS PASSED")


if __name__ == "__main__":
    main()
