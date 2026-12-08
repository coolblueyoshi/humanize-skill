#!/usr/bin/env python3
"""Optional `clever-api` backend for the humanize skill. Standard library only.

Sends text to CleverFiles' official humanize API (POST /v1/humanize) using the
user's own key from the CLEVER_API_KEY environment variable. Text above 3,000
words is chunked by paragraph (see chunk.py) and rejoined.

This script talks to the API only. It never opens, scripts, or automates the
cleverhumanizer.ai website; its Terms (section 6.3) forbid that.

Usage:
  python3 clever_api.py [--style normal|clear] [FILE]   (reads stdin if no FILE)

Exit codes:
  0  success, humanized text on stdout
  2  CLEVER_API_KEY is not set           (one-line reason on stderr)
  3  the API call failed or was unusable (one-line reason on stderr)
  4  bad arguments or unreadable input
On any non-zero exit, the skill falls back to the native backend.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Callable, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chunk import MAX_WORDS, join_chunks, split_into_chunks  # noqa: E402

# =====================================================================
# CLEVER API CONFIG: the ONLY place to edit when CleverFiles documents the API.
#
# The humanize API is waitlist-only and has no public documentation yet.
# Everything in this block is a best guess, NOT a verified contract.
# Once you have access, check each value against what CleverFiles sends you.
# BASE_URL can also be overridden with the CLEVER_API_BASE_URL env var.
# =====================================================================
BASE_URL = os.environ.get("CLEVER_API_BASE_URL", "https://api.cleverhumanizer.ai")  # UNVERIFIED
ENDPOINT = "/v1/humanize"
API_KEY_ENV = "CLEVER_API_KEY"
AUTH_HEADER_NAME = "Authorization"
AUTH_HEADER_VALUE = "Bearer {key}"                      # UNVERIFIED
TIMEOUT_SECONDS = 90
MAX_WORDS_PER_REQUEST = MAX_WORDS                       # Clever's per-request cap
STYLE_MAP = {"normal": "Normal", "clear": "Clear & Structured"}


def build_payload(text: str, style: str) -> dict:
    """Request body. UNVERIFIED field names."""
    return {"text": text, "style": STYLE_MAP[style]}


# Keys tried, in order, to find the rewritten text in the JSON response.
# Dotted paths reach into nested objects. UNVERIFIED.
RESPONSE_TEXT_PATHS = ("humanized_text", "output", "text", "result", "data.humanized_text", "data.text")
# =====================================================================
# END CLEVER API CONFIG
# =====================================================================


class CleverAPIError(RuntimeError):
    """The API could not be used. The message is a single line, safe to show."""


class MissingKeyError(CleverAPIError):
    pass


Opener = Callable[..., object]


def get_api_key(env: Optional[dict] = None) -> str:
    env = os.environ if env is None else env
    key = (env.get(API_KEY_ENV) or "").strip()
    if not key:
        raise MissingKeyError(f"{API_KEY_ENV} is not set")
    return key


def _dig(obj, path: str):
    for part in path.split("."):
        if not isinstance(obj, dict) or part not in obj:
            return None
        obj = obj[part]
    return obj


def parse_response(body: bytes) -> str:
    try:
        data = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise CleverAPIError("API returned a response that is not JSON")
    for path in RESPONSE_TEXT_PATHS:
        value = _dig(data, path)
        if isinstance(value, str) and value.strip():
            return value
    raise CleverAPIError("API response had no humanized text field")


def humanize_chunk(text: str, style: str, key: str, opener: Opener = urllib.request.urlopen) -> str:
    req = urllib.request.Request(
        BASE_URL.rstrip("/") + ENDPOINT,
        data=json.dumps(build_payload(text, style)).encode("utf-8"),
        method="POST",
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "humanize-skill/1.0 (+https://github.com/coolblueyoshi/humanize-skill)",
            AUTH_HEADER_NAME: AUTH_HEADER_VALUE.format(key=key),
        },
    )
    try:
        with opener(req, timeout=TIMEOUT_SECONDS) as resp:
            return parse_response(resp.read())
    except urllib.error.HTTPError as e:
        hint = {401: "key rejected", 403: "access denied (waitlist?)", 429: "rate limited"}.get(e.code, "")
        raise CleverAPIError(f"API returned HTTP {e.code}{' (' + hint + ')' if hint else ''}")
    except urllib.error.URLError as e:
        raise CleverAPIError(f"could not reach the API ({getattr(e, 'reason', e)})")
    except TimeoutError:
        raise CleverAPIError("API request timed out")


def humanize(text: str, style: str = "normal", key: Optional[str] = None,
             opener: Opener = urllib.request.urlopen,
             max_words: int = MAX_WORDS_PER_REQUEST) -> str:
    if style not in STYLE_MAP:
        raise ValueError(f"style must be one of {sorted(STYLE_MAP)}")
    key = key or get_api_key()
    chunks = split_into_chunks(text, max_words)
    rewritten = [humanize_chunk(c, style, key, opener) if c.strip() else c for c, _ in chunks]
    return join_chunks(rewritten, [s for _, s in chunks])


def main(argv: Optional[list] = None, opener: Opener = urllib.request.urlopen,
         env: Optional[dict] = None) -> int:
    p = argparse.ArgumentParser(description="humanize via the CleverFiles API")
    p.add_argument("--style", choices=sorted(STYLE_MAP), default="normal")
    p.add_argument("file", nargs="?")
    try:
        args = p.parse_args(argv)
    except SystemExit:
        return 4
    try:
        text = Path(args.file).read_text(encoding="utf-8") if args.file and args.file != "-" else sys.stdin.read()
    except OSError as e:
        print(f"clever-api: cannot read input ({e.strerror})", file=sys.stderr)
        return 4
    if not text.strip():
        print("clever-api: no input text", file=sys.stderr)
        return 4
    try:
        key = get_api_key(env)
        sys.stdout.write(humanize(text, args.style, key, opener))
        return 0
    except MissingKeyError as e:
        print(f"clever-api: {e}", file=sys.stderr)
        return 2
    except CleverAPIError as e:
        print(f"clever-api: {e}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
