from skillbridge import auth


def test_hash_password_roundtrip():
    stored = auth.hash_password("correct horse battery staple")
    assert "$" in stored
    assert auth.verify_password("correct horse battery staple", stored)
    assert not auth.verify_password("wrong password", stored)


def test_verify_password_rejects_malformed_hash():
    assert not auth.verify_password("whatever", "")
    assert not auth.verify_password("whatever", "not-a-valid-hash")
    assert not auth.verify_password("whatever", "salt$not-hex")


def test_safe_next_allows_only_local_paths():
    assert auth.safe_next("/lessons") == "/lessons"
    assert auth.safe_next("/learning/3?tab=evidence") == "/learning/3?tab=evidence"
    assert auth.safe_next("//evil.example") == "/"
    assert auth.safe_next("https://evil.example") == "/"
    assert auth.safe_next("") == "/"


def test_session_tokens_are_unguessable_and_distinct():
    first = auth.new_token()
    second = auth.new_token()
    assert len(first) >= 32
    assert first != second
    assert len(auth.new_csrf()) >= 24
