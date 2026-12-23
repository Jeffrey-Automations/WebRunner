"""
基於 ``requests`` 的 HTTP 測試命令，供 action JSON 與瀏覽器流程混用。
``requests``-backed HTTP commands so action JSON can mix API calls with
browser automation in the same script.

安全考量 / Security:
- 不關閉憑證驗證；CLAUDE.md 禁止 ``verify=False``。
  TLS verification stays on; CLAUDE.md disallows ``verify=False``.
- 預設逾時 30 秒；可透過參數調整，避免無限等待。
  Default timeout is 30s to avoid hanging calls; override per request.
"""
from __future__ import annotations

from typing import Any

import requests

from je_web_runner.utils.exception.exceptions import WebRunnerException
from je_web_runner.utils.logging.loggin_instance import web_runner_logger


class HttpAssertionError(WebRunnerException):
    """Raised when an HTTP assertion against the last response fails."""


_DEFAULT_TIMEOUT = 30
_state: dict[str, Any] = {"last_response": None}


def _allowed_url(url: str) -> str:
    if not isinstance(url, str) or not url:
        raise WebRunnerException("HTTP URL must be a non-empty string")
    if not url.startswith(("http://", "https://")):  # NOSONAR — scheme allow-list, not an outbound HTTP call
        raise WebRunnerException(f"HTTP URL must start with http:// or https://: {url!r}")
    return url


def _checked_verify(verify: Any) -> Any:
    """
    ``True``, ``None`` (the default, on) or the path of a CA bundle. ``requests`` turns certificate checks
    off for every false value, so ``False``, ``0`` and an empty path are refused.
    """
    if verify is None or verify is True or (isinstance(verify, str) and verify.strip()):
        return verify
    raise WebRunnerException(
        f"verify must be true or the path of a CA bundle, got {verify!r}: certificate checks cannot be turned off")


def _summarise(response: requests.Response) -> dict[str, Any]:
    """Return a JSON-friendly dict capturing the response state we care about."""
    summary: dict[str, Any] = {
        "status_code": response.status_code,
        "headers": dict(response.headers),
        "elapsed_ms": int(response.elapsed.total_seconds() * 1000),
        "text": response.text,
    }
    try:
        summary["json"] = response.json()
    except ValueError:
        summary["json"] = None
    _state["last_response"] = summary
    return summary


def http_request(
    method: str,
    url: str,
    timeout: int = _DEFAULT_TIMEOUT,
    headers: dict[str, str] | None = None,
    params: dict[str, Any] | None = None,
    json_body: Any = None,
    data: Any = None,
    **request_kwargs: Any,
) -> dict[str, Any]:
    """
    通用 HTTP 請求；其他 ``http_*`` 命令皆呼叫此函式
    Generic HTTP entry point; the verb-specific helpers delegate here.

    :param request_kwargs: passed to ``requests.request``. ``verify`` may name a CA bundle; it cannot turn
        certificate checks off.
    """
    safe_url = _allowed_url(url)
    if "verify" in request_kwargs:
        _checked_verify(request_kwargs["verify"])
    web_runner_logger.info(f"http_request {method.upper()} {safe_url}")
    response = requests.request(
        method.upper(),
        safe_url,
        timeout=timeout,
        headers=headers,
        params=params,
        json=json_body,
        data=data,
        **request_kwargs,
    )
    return _summarise(response)


def http_get(url: str, **kwargs: Any) -> dict[str, Any]:
    """Send a GET request through ``http_request`` and return its response dict."""
    return http_request("GET", url, **kwargs)


def http_post(url: str, **kwargs: Any) -> dict[str, Any]:
    """Send a POST request through ``http_request`` and return its response dict."""
    return http_request("POST", url, **kwargs)


def http_put(url: str, **kwargs: Any) -> dict[str, Any]:
    """Send a PUT request through ``http_request`` and return its response dict."""
    return http_request("PUT", url, **kwargs)


def http_patch(url: str, **kwargs: Any) -> dict[str, Any]:
    """Send a PATCH request through ``http_request`` and return its response dict."""
    return http_request("PATCH", url, **kwargs)


def http_delete(url: str, **kwargs: Any) -> dict[str, Any]:
    """Send a DELETE request through ``http_request`` and return its response dict."""
    return http_request("DELETE", url, **kwargs)


def get_last_response() -> dict[str, Any] | None:
    """Return the most recent ``_summarise`` output (or ``None``)."""
    return _state["last_response"]


def http_assert_status(expected: int) -> None:
    """
    斷言上一次回應的 HTTP 狀態碼
    Assert the last response's status code matches ``expected``.
    """
    last = _state["last_response"]
    if last is None:
        raise HttpAssertionError("no HTTP response recorded yet")
    status = last["status_code"]  # pylint: disable=unsubscriptable-object  # None is excluded above
    if status != int(expected):
        raise HttpAssertionError(
            f"expected status {expected}, got {status}"
        )


def http_assert_json_contains(key: str, expected: Any) -> None:
    """
    斷言上一次 JSON 回應於 ``key`` 的值等於 ``expected``
    Assert ``last_response.json[key] == expected``. Raises if no JSON body.
    """
    last = _state["last_response"]
    if last is None:
        raise HttpAssertionError("no HTTP response recorded yet")
    body = last.get("json")
    if not isinstance(body, dict):
        raise HttpAssertionError("last response has no JSON body to inspect")
    if key not in body:
        raise HttpAssertionError(f"key {key!r} not in JSON body: {sorted(body.keys())}")
    if body[key] != expected:
        raise HttpAssertionError(
            f"json[{key!r}] expected {expected!r}, got {body[key]!r}"
        )


def reset_state() -> None:
    """Clear the recorded last_response (mainly for tests)."""
    _state["last_response"] = None
