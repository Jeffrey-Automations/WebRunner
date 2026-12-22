"""
Selenium、Playwright 與 DevTools 的 cookie 欄位轉換
Cookies in the shape each side takes.

Playwright and the DevTools protocol name a cookie's fields alike and give a session cookie the expiry
``-1``; Selenium calls the expiry ``expiry``, wants whole seconds and leaves it out for a session cookie.
A cookie file has Selenium's shape whichever backend wrote it, so either one can load it.
"""
from __future__ import annotations

import json
from typing import Any

from je_web_runner.utils.exception.exceptions import WebRunnerException

_SHARED_FIELDS = ("name", "value", "domain", "path", "httpOnly", "secure", "sameSite")
_SESSION_COOKIE = -1


def selenium_cookie(cookie: dict[str, Any]) -> dict[str, Any]:
    """A Playwright or DevTools cookie as Selenium gives it; a session cookie has no ``expiry``."""
    converted = {field: cookie[field] for field in _SHARED_FIELDS if field in cookie}
    expires = cookie.get("expires", _SESSION_COOKIE)
    if isinstance(expires, (int, float)) and expires != _SESSION_COOKIE:
        converted["expiry"] = int(expires)
    return converted


def devtools_cookie(cookie: dict[str, Any]) -> dict[str, Any]:
    """
    A Selenium cookie as Playwright and the DevTools protocol take it. ``url`` is kept: they accept it in
    place of ``domain`` and ``path``. A cookie given by its domain gets the path ``/`` when it has none.
    """
    converted = {field: cookie[field] for field in (*_SHARED_FIELDS, "url") if cookie.get(field) is not None}
    if "domain" in converted:
        converted.setdefault("path", "/")
    expires = cookie.get("expiry", cookie.get("expires"))
    if expires is not None and expires != _SESSION_COOKIE:
        converted["expires"] = expires
    return converted


def belongs_to_host(cookie: dict[str, Any], host: str) -> bool:
    """Whether a page of ``host`` may set ``cookie``: its domain is the host or a parent of it."""
    domain = str(cookie.get("domain") or host).lstrip(".").lower()
    return host.lower() == domain or host.lower().endswith(f".{domain}")


def write_cookie_file(file_path: str, cookies: list[dict[str, Any]]) -> None:
    """Write ``cookies`` (in Selenium's shape) to ``file_path`` as a JSON list."""
    with open(file_path, "w", encoding="utf-8") as cookie_file:
        json.dump(cookies, cookie_file, ensure_ascii=False, indent=2)


def read_cookie_file(file_path: str) -> list[dict[str, Any]]:
    """The cookies of a file :func:`write_cookie_file` wrote."""
    with open(file_path, encoding="utf-8") as cookie_file:
        cookies = json.load(cookie_file)
    if not isinstance(cookies, list) or not all(isinstance(cookie, dict) for cookie in cookies):
        raise WebRunnerException(f"{file_path} is not a cookie file: it must hold a JSON list of cookies")
    return cookies
