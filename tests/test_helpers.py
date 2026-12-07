from skillbridge.app import as_int, normalize_tags, status_phrase


def test_normalize_tags_deduplicates_and_limits():
    assert normalize_tags(" 微信，防走失、微信  手机 ") == "微信,防走失,手机"
    assert normalize_tags("a,b,c,d,e,f,g,h,i,j") == "a,b,c,d,e,f,g,h"
    assert normalize_tags("") == ""


def test_as_int_handles_invalid_values():
    assert as_int("12") == 12
    assert as_int(None) == 0
    assert as_int("not-a-number", 7) == 7


def test_status_phrase_returns_http_reason():
    assert status_phrase(200) == "OK"
    assert status_phrase(404) == "Not Found"
    assert status_phrase(999) == "OK"
