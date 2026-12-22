"""
遮罩日誌與輸出中的憑證
Masks credentials in what WebRunner logs and prints: URL secrets, and the values of arguments and result
fields whose name says that they hold one.
"""
from __future__ import annotations

import ast
import re
from typing import Any, Mapping

MASKED_VALUE = "***MASKED***"
SENSITIVE_WORDS = r"passw(?:or)?d|card[-_]?number|cvv|cvc|ssn|secret|token|api[-_]?key|otp|passcode"

_URL_SECRET_RE = re.compile(f"([?&#;][^=&#;]*(?:{SENSITIVE_WORDS})[^=&#;]*=)[^&#;]*", re.IGNORECASE)
_URL_USERINFO_RE = re.compile(r"(//[^/@:?#]*:)[^/@?#]*@")
# The same secrets inside running text, where the URL ends at a space or a quote.
_TEXT_SECRET_RE = re.compile(
    rf"([?&#;][\w.\-\[\]%]*(?:{SENSITIVE_WORDS})[\w.\-\[\]%]*=)[^&#;\s'\"<>)]+", re.IGNORECASE)
_TEXT_USERINFO_RE = re.compile(r"(//[^/@:?#\s'\"]*:)[^/@?#\s'\"]+@")
_HEADER_RE = re.compile(
    r"(authorization['\"]?\s*[:=]\s*['\"]?(?:(?:bearer|basic|digest|token)\s+)?)[^\s'\",}<]+", re.IGNORECASE)
_SECRET_NAME_RE = re.compile(rf"{SENSITIVE_WORDS}|authorization|cookie|credential|private[-_]?key", re.IGNORECASE)
_RECORD_KEY_RE = re.compile(r"(?P<head>execute(?:\[\d+\])?: )(?P<action>.*?)(?P<number> #\d+)?\Z", re.DOTALL)
# Names that say where a secret is, or describe it, and do not hold it: ``password_env``, ``token_url``.
_NOT_A_SECRET_RE = re.compile(
    r"(?:_env|_url|_uri|_path|_file|_type|_name|_count|_limit|_budget|_field|_header|_length|_len|_ms|_seconds"
    r"|tokens)$", re.IGNORECASE)


def mask_url(url: str) -> str:
    """
    遮罩 URL 中的密碼與敏感參數值
    Mask the password of ``user:password@host`` and the value of every query or
    fragment parameter whose name looks sensitive (``token``, ``api_key`` …).
    """
    without_password = _URL_USERINFO_RE.sub(rf"\g<1>{MASKED_VALUE}@", url)
    return _URL_SECRET_RE.sub(rf"\g<1>{MASKED_VALUE}", without_password)


def mask_text(text: str) -> str:
    """
    Mask the secrets of every URL, and the value of every ``Authorization`` header, in ``text``, such as an
    error message that quotes a request.
    """
    without_password = _TEXT_USERINFO_RE.sub(rf"\g<1>{MASKED_VALUE}@", text)
    without_headers = _HEADER_RE.sub(rf"\g<1>{MASKED_VALUE}", without_password)
    return _TEXT_SECRET_RE.sub(rf"\g<1>{MASKED_VALUE}", without_headers)


def names_a_secret(name: Any) -> bool:
    """True when an argument or a field of this name holds a credential."""
    return isinstance(name, str) and bool(_SECRET_NAME_RE.search(name)) and not _NOT_A_SECRET_RE.search(name)


def _is_literal(value: Any) -> bool:
    """False for no value, a flag, and ``${ENV.PASSWORD}``, which names the secret and does not hold it."""
    if value in (None, "") or isinstance(value, bool):
        return False
    return not (isinstance(value, str) and value.startswith("${") and value.endswith("}"))


def _holds_a_secret_value(pair: Mapping) -> bool:
    """True for a ``name`` / ``value`` pair that is a cookie, or whose name says that it is a credential."""
    return "value" in pair and "name" in pair and ("domain" in pair or names_a_secret(pair["name"]))


def mask_secrets(value: Any) -> Any:
    """
    複製資料並遮罩其中的憑證
    A copy of ``value`` (an action, its arguments or its result) in which the value of every key that
    names a credential is masked, and every string has the secrets of its URLs masked. Objects that are
    not JSON data are returned as they are. A placeholder such as ``${ENV.PASSWORD}`` is kept.
    """
    if isinstance(value, Mapping):
        hidden = {"value"} if _holds_a_secret_value(value) else set()
        return {key: MASKED_VALUE if (key in hidden or names_a_secret(key)) and _is_literal(item)
                else mask_secrets(item) for key, item in value.items()}
    if isinstance(value, list):
        return [mask_secrets(item) for item in value]
    if isinstance(value, tuple) and not hasattr(value, "_fields"):  # a named tuple is not rebuilt from an iterable
        return tuple(mask_secrets(item) for item in value)
    return mask_text(value) if isinstance(value, str) else value


def mask_record_key(key: str) -> str:
    """
    遮罩結果字典的鍵（``execute: [...]``）
    Mask the key of an executor record, ``execute: <the action as written>`` with an optional `` #2``.
    """
    parts = _RECORD_KEY_RE.match(key)
    if parts is None:
        return mask_text(key)
    try:
        action = ast.literal_eval(parts["action"])
    except (ValueError, SyntaxError, MemoryError, RecursionError):  # not the repr of plain data
        return mask_text(key)
    return f"{parts['head']}{mask_secrets(action)}{parts['number'] or ''}"
