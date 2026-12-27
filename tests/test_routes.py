import re
from io import BytesIO
from urllib.parse import urlencode

import pytest
from wsgiref.util import setup_testing_defaults

from skillbridge import db
from skillbridge.app import app

CSRF_RE = re.compile(r'name="csrf" value="([^"]+)"')


class Client:
    def __init__(self):
        self.cookie = ""

    def request(self, path, method="GET", data=None):
        environ = {}
        setup_testing_defaults(environ)
        environ["REQUEST_METHOD"] = method
        if "?" in path:
            path, query_string = path.split("?", 1)
        else:
            query_string = ""
        environ["PATH_INFO"] = path
        environ["QUERY_STRING"] = query_string
        body = urlencode(data or {}).encode("utf-8")
        environ["wsgi.input"] = BytesIO(body)
        environ["CONTENT_LENGTH"] = str(len(body))
        environ["CONTENT_TYPE"] = "application/x-www-form-urlencoded"
        if self.cookie:
            environ["HTTP_COOKIE"] = self.cookie

        captured = {}

        def start_response(status, headers, exc_info=None):
            captured["status"] = status
            captured["headers"] = headers

        chunks = app(environ, start_response)
        body_bytes = b"".join(chunks)
        headers = captured["headers"]
        for key, value in headers:
            if key.lower() == "set-cookie":
                self.cookie = value.split(";", 1)[0]
        return int(captured["status"].split()[0]), headers, body_bytes.decode("utf-8")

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
    db.init_db()
    return Client()


def extract_csrf(html):
    match = CSRF_RE.search(html)
    assert match, "page should contain a CSRF token"
    return match.group(1)


def test_protected_page_redirects_to_login(client):
    status, headers, _ = client.request("/portfolio")
    assert status == 303
    location = dict(headers)["Location"]
    assert location.startswith("/login?next=")


def test_login_sets_session_and_opens_dashboard(client):
    client.login()
    status, _, body = client.request("/")
    assert status == 200
    assert "你好，小李" in body


def test_start_learning_creates_a_record(client):
    client.login()
    status, _, body = client.request("/lessons/3")
    assert status == 200
    csrf = extract_csrf(body)

    status, headers, _ = client.request("/lessons/3/start", "POST", {"csrf": csrf})
    assert status == 303
    location = dict(headers)["Location"]
    assert location.startswith("/learning/")

    status, _, body = client.request(location)
    assert status == 200
    assert "提交证据" in body


def test_submit_evidence_moves_record_to_submitted(client):
    client.login()
    _, _, lesson_html = client.request("/lessons/3")
    csrf = extract_csrf(lesson_html)
    _, headers, _ = client.request("/lessons/3/start", "POST", {"csrf": csrf})
    learning_url = dict(headers)["Location"]

    _, _, learning_html = client.request(learning_url)
    csrf = extract_csrf(learning_html)
    status, _, _ = client.request(
        learning_url + "/submit",
        "POST",
        {"csrf": csrf, "evidence": "completed the exercise and saved a photo."},
    )
    assert status == 303
    with db.db() as conn:
        record = conn.execute(
            "SELECT status FROM learning_records WHERE lesson_id = 3 AND learner_id = 1"
        ).fetchone()
    assert record["status"] == "submitted"


def test_author_feedback_completes_learning(client):
    client.login()
    status, _, body = client.request("/learning/3/feedback")
    assert status == 200
    csrf = extract_csrf(body)
    status, _, _ = client.request(
        "/learning/3/feedback",
        "POST",
        {
            "action": "feedback",
            "csrf": csrf,
            "clarity": "5",
            "usability": "4",
            "would_learn_again": "5",
            "comment": "步骤清楚，下次可以再补一张截图。",
        },
    )
    assert status == 303
    with db.db() as conn:
        record = conn.execute("SELECT status FROM learning_records WHERE id = 3").fetchone()
        feedback = conn.execute(
            "SELECT COUNT(*) AS n FROM feedbacks WHERE learning_id = 3"
        ).fetchone()
    assert record["status"] == "completed"
    assert feedback["n"] == 1


def test_csrf_is_required_for_profile_update(client):
    client.login()
    status, _, _ = client.request(
        "/profile", "POST", {"action": "profile", "teach_tags": "微信"}
    )
    assert status == 400


def test_lesson_form_rejects_missing_csrf(client):
    client.login()
    status, _, _ = client.request(
        "/lessons/new",
        "POST",
        {
            "action": "save",
            "title": "测试微课",
            "category": "digital",
            "goal": "学完后能独立完成一次测试操作。",
            "steps": "第一步\n第二步\n第三步",
            "task": "完成一次测试操作。",
            "evidence": "一句说明和一张截图。",
        },
    )
    assert status == 400


def test_lesson_form_enforces_three_to_seven_steps(client):
    client.login()
    _, _, html = client.request("/lessons/new")
    token = extract_csrf(html)
    payload = {
        "action": "save",
        "csrf": token,
        "title": "步骤边界微课",
        "category": "digital",
        "goal": "学完后能独立完成一次测试操作。",
        "task": "完成一次测试操作。",
        "evidence": "一句说明和一张截图。",
    }
    too_few = "第一步\n第二步"
    too_many = "\n".join("第%d步" % i for i in range(1, 9))
    for steps in (too_few, too_many):
        status, _, body = client.request("/lessons/new", "POST", dict(payload, steps=steps))
        assert status == 200
        assert "步骤请写 3—7 行" in body
    with db.db() as conn:
        count = conn.execute("SELECT COUNT(*) AS n FROM lessons").fetchone()["n"]
    assert count == 4


def test_feedback_update_does_not_duplicate(client):
    client.login()
    for clarity in ("5", "3"):
        _, _, html = client.request("/learning/3/feedback")
        token = extract_csrf(html)
        status, _, _ = client.request(
            "/learning/3/feedback",
            "POST",
            {
                "action": "feedback",
                "csrf": token,
                "clarity": clarity,
                "usability": "4",
                "would_learn_again": "5",
                "comment": "更新后的反馈。",
            },
        )
        assert status == 303
    with db.db() as conn:
        count = conn.execute(
            "SELECT COUNT(*) AS n FROM feedbacks WHERE learning_id = 3"
        ).fetchone()["n"]
        clarity = conn.execute(
            "SELECT clarity FROM feedbacks WHERE learning_id = 3"
        ).fetchone()["clarity"]
    assert count == 1
    assert clarity == 3


def test_catalog_search_matches_author(client):
    client.login()
    status, _, body = client.request("/lessons?" + urlencode({"q": "陈伯"}))
    assert status == 200
    assert "木工入门：做一只小板凳" in body
    assert "红烧肉：从选肉到收汁" not in body


def test_register_redirects_to_login(client):
    status, headers, _ = client.request(
        "/register",
        "POST",
        {
            "action": "register",
            "course_code": "BRIDGE2026",
            "name": "新学员",
            "password": "123456",
            "confirm": "123456",
        },
    )
    assert status == 303
    assert dict(headers)["Location"].startswith("/login?msg=")
    assert client.cookie == ""
