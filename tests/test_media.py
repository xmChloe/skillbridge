from skillbridge import media


def test_parse_bilibili_accepts_bvid_and_urls():
    empty = media.parse_bilibili("")
    assert empty["valid"] and empty["empty"]

    bare = media.parse_bilibili("BV1xx411c7mD")
    assert bare["valid"]
    assert bare["bvid"] == "BV1xx411c7mD"
    assert bare["p"] == 1 and bare["t"] == 0
    assert "player.bilibili.com/player.html?bvid=BV1xx411c7mD" in bare["embed_url"]

    full = media.parse_bilibili(
        "推荐看这个：https://www.bilibili.com/video/BV1ab411c7mD?p=2&t=01:35 讲得很细"
    )
    assert full["valid"]
    assert full["bvid"] == "BV1ab411c7mD"
    assert full["p"] == 2
    assert full["t"] == 95
    assert "t=95" in full["watch_url"]


def test_parse_bilibili_rejects_non_bilibili_and_bad_input():
    assert not media.parse_bilibili("https://evil.example/video/BV1xx411c7mD")["valid"]
    assert not media.parse_bilibili("javascript:alert(1)")["valid"]
    assert not media.parse_bilibili("随便写的一段话没有BV号")["valid"]


def test_validate_image_upload_checks_magic_bytes_and_blocks_svg():
    png_bytes = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
    ok, ext, err = media.validate_image_upload("screen.png", png_bytes)
    assert ok and ext == ".png" and err == ""

    jpg_bytes = b"\xff\xd8\xff\xe0" + b"\x00" * 32
    ok, ext, _ = media.validate_image_upload("photo.jpeg", jpg_bytes)
    assert ok and ext == ".jpg"

    webp_bytes = b"RIFF\x24\x00\x00\x00WEBP" + b"\x00" * 20
    ok, ext, _ = media.validate_image_upload("pic.webp", webp_bytes)
    assert ok and ext == ".webp"

    # Reject SVG (XSS prevention), mismatched header, empty, oversized
    assert not media.validate_image_upload("evil.svg", b"<svg></svg>")[0]
    assert not media.validate_image_upload("fake.png", b"not actually a png")[0]
    assert not media.validate_image_upload("mismatch.png", jpg_bytes)[0]
    assert not media.validate_image_upload("empty.png", b"")[0]
    assert not media.validate_image_upload("huge.png", png_bytes, max_bytes=16)[0]


def test_evaluate_click_distinguishes_hit_trap_and_miss():
    step = {
        "target_x": 0.1,
        "target_y": 0.8,
        "target_w": 0.3,
        "target_h": 0.1,
        "success_msg": "点对了！",
        "traps": [
            {
                "x": 0.1,
                "y": 0.1,
                "w": 0.8,
                "h": 0.15,
                "label": "假广告横幅",
                "warning": "这是广告，别点！",
            }
        ],
    }

    hit = media.evaluate_click(step, 0.25, 0.85)
    assert hit["outcome"] == "hit"
    assert hit["message"] == "点对了！"

    trap = media.evaluate_click(step, 0.5, 0.15)
    assert trap["outcome"] == "trap"
    assert trap["trap_label"] == "假广告横幅"
    assert "广告" in trap["message"]

    miss = media.evaluate_click(step, 0.8, 0.5)
    assert miss["outcome"] == "miss"
    assert "左下" in miss["direction"]


def test_normalize_rect_and_traps_clamping():
    rect = media.normalize_rect(0.95, 0.95, 0.2, 0.2)
    assert 0.0 <= rect["x"] <= 1.0
    assert rect["x"] + rect["w"] <= 1.0
    assert rect["y"] + rect["h"] <= 1.0

    many = [{"x": 0.1, "y": 0.1, "w": 0.1, "h": 0.1, "label": f"T{i}"} for i in range(12)]
    traps = media.parse_traps_json(many)
    assert len(traps) == 8
