# -*- coding: utf-8 -*-
"""Pure-stdlib helpers for Bilibili parsing, safe image uploads, multipart forms, and click evaluation.

Strictly Python 3.8+ compatible (no Path.is_relative_to, no str.removeprefix, no cgi module).
"""

from __future__ import annotations

import json
import re
from email.parser import BytesParser
from email.policy import default as email_default_policy
from urllib.parse import parse_qs, urlparse

BVID_RE = re.compile(r"\b(BV[0-9A-Za-z]{10})\b")
URL_RE = re.compile(r"https?://[^\s<>\"']+")
ALLOWED_BILI_HOSTS = {
    "bilibili.com",
    "www.bilibili.com",
    "m.bilibili.com",
    "player.bilibili.com",
}
MAX_IMAGE_BYTES = 3 * 1024 * 1024  # 3 MB
ALLOWED_IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}


def parse_time_seconds(raw: str) -> int:
    """Parse seconds ('95' or '95s') or 'mm:ss' / 'hh:mm:ss' into non-negative int seconds."""
    text = (raw or "").strip().lower()
    if not text:
        return 0
    if text.endswith("s"):
        text = text[:-1]
    if text.isdigit():
        return max(0, min(int(text), 86400))
    parts = text.split(":")
    if 2 <= len(parts) <= 3 and all(p.isdigit() for p in parts):
        nums = [int(p) for p in parts]
        if len(parts) == 2:
            return max(0, min(nums[0] * 60 + nums[1], 86400))
        return max(0, min(nums[0] * 3600 + nums[1] * 60 + nums[2], 86400))
    return 0


def parse_bilibili(raw: str) -> dict:
    """Validate and extract Bilibili BV ID, part (p), and timestamp (t) from URL, share text, or BV ID."""
    text = (raw or "").strip()
    if not text:
        return {
            "valid": True,
            "empty": True,
            "bvid": "",
            "p": 1,
            "t": 0,
            "embed_url": "",
            "watch_url": "",
            "error": "",
        }

    # If user pasted URLs, ensure any URL belongs to bilibili.com (reject arbitrary external/JS links).
    urls = URL_RE.findall(text)
    page = 1
    start_t = 0
    if urls:
        bili_url = None
        for u in urls:
            parsed = urlparse(u)
            host = (parsed.hostname or "").lower()
            if host in ALLOWED_BILI_HOSTS:
                bili_url = parsed
                break
        if bili_url is None:
            return {
                "valid": False,
                "empty": False,
                "bvid": "",
                "p": 1,
                "t": 0,
                "embed_url": "",
                "watch_url": "",
                "error": "仅支持 B 站（bilibili.com）视频链接或 BV 号，请检查链接格式。",
            }
        qs = parse_qs(bili_url.query)
        if "p" in qs and qs["p"][0].isdigit():
            page = max(1, min(int(qs["p"][0]), 999))
        elif "page" in qs and qs["page"][0].isdigit():
            page = max(1, min(int(qs["page"][0]), 999))
        if "t" in qs:
            start_t = parse_time_seconds(qs["t"][0])
    elif "://" in text or text.lower().startswith("javascript:"):
        return {
            "valid": False,
            "empty": False,
            "bvid": "",
            "p": 1,
            "t": 0,
            "embed_url": "",
            "watch_url": "",
            "error": "不支持该链接协议，请填写 B 站视频链接或 BV 号。",
        }

    match = BVID_RE.search(text)
    if not match:
        return {
            "valid": False,
            "empty": False,
            "bvid": "",
            "p": 1,
            "t": 0,
            "embed_url": "",
            "watch_url": "",
            "error": "未识别到有效的 B 站 BV 号（例如 BV1xx411c7mD）。",
        }

    bvid = match.group(1)
    embed_url = (
        f"https://player.bilibili.com/player.html?bvid={bvid}&page={page}&t={start_t}"
        "&high_quality=1&autoplay=0"
    )
    watch_url = f"https://www.bilibili.com/video/{bvid}?p={page}"
    if start_t > 0:
        watch_url += f"&t={start_t}"
    return {
        "valid": True,
        "empty": False,
        "bvid": bvid,
        "p": page,
        "t": start_t,
        "embed_url": embed_url,
        "watch_url": watch_url,
        "error": "",
    }


def validate_image_upload(
    filename: str, data: bytes, max_bytes: int = MAX_IMAGE_BYTES
) -> tuple:
    """Validate uploaded raster image (PNG/JPG/WEBP only, magic bytes checked, no SVG XSS)."""
    if not data:
        return False, "", "上传文件为空，请重新选择图片。"
    if len(data) > max_bytes:
        return False, "", "图片超过 3MB 大小限制，请压缩后再上传。"

    lower = (filename or "").strip().lower()
    ext = ""
    if "." in lower:
        ext = "." + lower.rsplit(".", 1)[-1]
    if ext == ".svg":
        return False, "", "出于安全考虑，不支持上传 SVG 文件，请上传 PNG、JPG 或 WEBP 图片。"
    if ext not in ALLOWED_IMAGE_EXTS:
        return False, "", "仅支持 PNG、JPG、WEBP 格式的截图或照片。"

    detected = ""
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        detected = ".png"
    elif data.startswith(b"\xff\xd8\xff"):
        detected = ".jpg"
    elif len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        detected = ".webp"

    if not detected:
        return False, "", "文件内容不是有效的 PNG/JPG/WEBP 图片，请勿修改文件后缀。"
    if (ext == ".png" and detected != ".png") or (
        ext in (".jpg", ".jpeg") and detected != ".jpg"
    ) or (ext == ".webp" and detected != ".webp"):
        return False, "", "图片后缀与实际文件格式不一致，请重新选择真实图片。"

    return True, detected, ""


def parse_multipart(environ, max_bytes: int = 4 * 1024 * 1024) -> tuple:
    """Parse multipart/form-data without the deprecated cgi module (Python 3.8–3.13 safe)."""
    content_type = environ.get("CONTENT_TYPE", "")
    if "multipart/form-data" not in content_type.lower():
        return {}, {}
    try:
        length = int(environ.get("CONTENT_LENGTH") or 0)
    except ValueError:
        length = 0
    if length <= 0 or length > max_bytes:
        return {}, {}

    raw_body = environ["wsgi.input"].read(length)
    header_block = (
        f"Content-Type: {content_type}\r\nMIME-Version: 1.0\r\n\r\n".encode("utf-8")
    )
    msg = BytesParser(policy=email_default_policy).parsebytes(header_block + raw_body)

    fields = {}
    files = {}
    if not msg.is_multipart():
        return fields, files

    for part in msg.iter_parts():
        name = part.get_param("name", header="content-disposition")
        if not name:
            continue
        filename = part.get_filename()
        payload = part.get_payload(decode=True) or b""
        if filename is not None:
            files[name] = {
                "filename": filename,
                "data": payload,
                "content_type": part.get_content_type(),
            }
        else:
            fields[name] = payload.decode("utf-8", errors="replace")
    return fields, files


def clamp01(value, default: float = 0.0) -> float:
    try:
        num = float(value)
    except (TypeError, ValueError):
        num = default
    if num < 0.0:
        return 0.0
    if num > 1.0:
        return 1.0
    return round(num, 4)


def normalize_rect(x, y, w, h, min_size: float = 0.03) -> dict:
    """Normalize a rectangle to [0, 1] bounds with minimum clickable dimensions."""
    nx = clamp01(x, 0.1)
    ny = clamp01(y, 0.1)
    nw = max(min_size, clamp01(w, 0.2))
    nh = max(min_size, clamp01(h, 0.1))
    if nx + nw > 1.0:
        nx = max(0.0, round(1.0 - nw, 4))
    if ny + nh > 1.0:
        ny = max(0.0, round(1.0 - nh, 4))
    nw = round(min(nw, 1.0 - nx), 4)
    nh = round(min(nh, 1.0 - ny), 4)
    return {"x": nx, "y": ny, "w": nw, "h": nh}


def parse_traps_json(raw) -> list:
    """Safely parse and normalize trap zones JSON (max 8 traps per step)."""
    if isinstance(raw, str):
        try:
            items = json.loads(raw or "[]")
        except ValueError:
            items = []
    elif isinstance(raw, list):
        items = raw
    else:
        items = []

    result = []
    for item in items[:8]:
        if not isinstance(item, dict):
            continue
        rect = normalize_rect(
            item.get("x", 0.1),
            item.get("y", 0.1),
            item.get("w", 0.2),
            item.get("h", 0.1),
        )
        label = str(item.get("label", "")).strip()[:40] or "常见误点区"
        warning = (
            str(item.get("warning", "")).strip()[:200]
            or "注意！这里是容易误点的陷阱或广告区域，请换个位置再试试。"
        )
        result.append(
            {
                "x": rect["x"],
                "y": rect["y"],
                "w": rect["w"],
                "h": rect["h"],
                "label": label,
                "warning": warning,
            }
        )
    return result


def point_in_rect(x: float, y: float, rx: float, ry: float, rw: float, rh: float) -> bool:
    return rx <= x <= (rx + rw) and ry <= y <= (ry + rh)


def _direction_hint(x: float, y: float, cx: float, cy: float) -> str:
    dx = cx - x
    dy = cy - y
    horiz = ""
    vert = ""
    if dx > 0.06:
        horiz = "右"
    elif dx < -0.06:
        horiz = "左"
    if dy > 0.06:
        vert = "下"
    elif dy < -0.06:
        vert = "上"
    combined = horiz + vert
    return (combined + "方") if combined else "附近"


def evaluate_click(step: dict, x: float, y: float) -> dict:
    """Evaluate a learner's normalized click (x, y) against target and traps."""
    cx = clamp01(x, 0.5)
    cy = clamp01(y, 0.5)
    tx = float(step["target_x"])
    ty = float(step["target_y"])
    tw = float(step["target_w"])
    th = float(step["target_h"])

    if point_in_rect(cx, cy, tx, ty, tw, th):
        return {
            "outcome": "hit",
            "trap_label": "",
            "direction": "",
            "message": step.get("success_msg") or "点对了，进入下一步！",
        }

    traps = step.get("traps")
    if traps is None:
        traps = parse_traps_json(step.get("traps_json", "[]"))

    for trap in traps:
        if point_in_rect(cx, cy, trap["x"], trap["y"], trap["w"], trap["h"]):
            return {
                "outcome": "trap",
                "trap_label": trap["label"],
                "direction": "",
                "message": trap["warning"],
            }

    center_x = tx + tw / 2.0
    center_y = ty + th / 2.0
    direction = _direction_hint(cx, cy, center_x, center_y)
    return {
        "outcome": "miss",
        "trap_label": "",
        "direction": direction,
        "message": f"还没点到目标位置哦，目标按钮在刚才点击位置的{direction}，再找找看。",
    }
