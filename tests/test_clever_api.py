"""API client tests. No network: every HTTP call goes through a fake opener."""
import io
import json
import urllib.error

import pytest

import clever_api
from clever_api import CleverAPIError, MissingKeyError


class FakeResponse:
    def __init__(self, body: bytes):
        self._body = body

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class FakeOpener:
    """Records requests; replies with a callable(request_json) -> response or exception."""

    def __init__(self, reply):
        self.reply = reply
        self.requests = []

    def __call__(self, req, timeout=None):
        payload = json.loads(req.data.decode("utf-8"))
        self.requests.append({"url": req.full_url, "method": req.get_method(),
                              "headers": dict(req.header_items()), "json": payload,
                              "timeout": timeout})
        result = self.reply(payload)
        if isinstance(result, BaseException):
            raise result
        return FakeResponse(result)


def echo_upper(payload):
    return json.dumps({"humanized_text": payload["text"].upper()}).encode()


def test_request_shape_and_auth():
    opener = FakeOpener(echo_upper)
    out = clever_api.humanize("hello there", "clear", key="sk-test", opener=opener)
    assert out == "HELLO THERE"
    (req,) = opener.requests
    assert req["method"] == "POST"
    assert req["url"].endswith("/v1/humanize")
    assert req["json"] == {"text": "hello there", "style": "Clear & Structured"}
    assert req["headers"]["Authorization"] == "Bearer sk-test"
    assert req["headers"]["Content-type"] == "application/json"
    assert req["timeout"] == clever_api.TIMEOUT_SECONDS


def test_style_mapping():
    assert clever_api.build_payload("x", "normal")["style"] == "Normal"
    assert clever_api.build_payload("x", "clear")["style"] == "Clear & Structured"
    with pytest.raises(ValueError):
        clever_api.humanize("x", "fancy", key="k", opener=FakeOpener(echo_upper))


@pytest.mark.parametrize("body,expected", [
    ({"humanized_text": "a"}, "a"),
    ({"output": "b"}, "b"),
    ({"text": "c"}, "c"),
    ({"data": {"humanized_text": "d"}}, "d"),
])
def test_parse_response_variants(body, expected):
    assert clever_api.parse_response(json.dumps(body).encode()) == expected


@pytest.mark.parametrize("body", [b"<html>nope</html>", b'{"status": "ok"}', b'{"text": "   "}'])
def test_parse_response_unusable(body):
    with pytest.raises(CleverAPIError):
        clever_api.parse_response(body)


def test_long_text_is_chunked_and_rejoined():
    paras = [" ".join([f"p{i}"] * 1500) for i in range(4)]  # 6,000 words
    text = "\n\n".join(paras)
    opener = FakeOpener(echo_upper)
    out = clever_api.humanize(text, "normal", key="k", opener=opener)
    assert len(opener.requests) == 2
    assert all(len(r["json"]["text"].split()) <= 3000 for r in opener.requests)
    assert out == text.upper()


@pytest.mark.parametrize("exc,needle", [
    (urllib.error.HTTPError("u", 401, "Unauthorized", {}, io.BytesIO(b"")), "401"),
    (urllib.error.HTTPError("u", 429, "Too Many", {}, io.BytesIO(b"")), "rate limited"),
    (urllib.error.HTTPError("u", 500, "Boom", {}, io.BytesIO(b"")), "500"),
    (urllib.error.URLError("Name or service not known"), "could not reach"),
    (TimeoutError(), "timed out"),
])
def test_http_failures_raise_clean_errors(exc, needle):
    with pytest.raises(CleverAPIError) as info:
        clever_api.humanize("hi", "normal", key="sk-secret", opener=FakeOpener(lambda p: exc))
    msg = str(info.value)
    assert needle in msg
    assert "\n" not in msg
    assert "sk-secret" not in msg


def test_get_api_key():
    assert clever_api.get_api_key({"CLEVER_API_KEY": " k "}) == "k"
    with pytest.raises(MissingKeyError):
        clever_api.get_api_key({})
    with pytest.raises(MissingKeyError):
        clever_api.get_api_key({"CLEVER_API_KEY": "  "})
