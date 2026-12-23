"""
原生 Chrome DevTools Protocol (CDP) 命令直通，給進階情境用。
Pass-through to raw Chrome DevTools Protocol for advanced scenarios that
WebRunner's higher-level helpers don't cover.

注意 / Note:
- CDP 僅 Chromium 系（Chrome / Edge / Chromium）支援；Firefox / WebKit 會丟錯。
  CDP only works on Chromium-family browsers (Chrome / Edge / Chromium);
  calling on Firefox / WebKit raises.
"""
from __future__ import annotations

from typing import Any
from weakref import WeakKeyDictionary

from je_web_runner.utils.exception.exceptions import WebRunnerException
from je_web_runner.utils.logging.loggin_instance import web_runner_logger
from je_web_runner.webdriver.devtools import send_devtools
from je_web_runner.webdriver.playwright_wrapper import playwright_wrapper_instance
from je_web_runner.webdriver.webdriver_wrapper import webdriver_wrapper_instance


class CDPError(WebRunnerException):
    """Raised when a CDP command cannot be issued."""


# One Playwright CDP session per page, so that not every command opens a new one. The page itself is the
# key: the ``id`` of a page that is gone can belong to a new one, which would get the closed session.
_pw_cdp_sessions: WeakKeyDictionary[Any, Any] = WeakKeyDictionary()


def selenium_cdp(method: str, params: dict[str, Any] | None = None) -> Any:
    """
    在當前 Selenium driver 執行 CDP 命令
    Issue a CDP command via the active Selenium driver.
    """
    web_runner_logger.info(f"selenium_cdp: {method}")
    driver = webdriver_wrapper_instance.current_webdriver
    if driver is None:
        raise CDPError("no Selenium driver active")
    if not hasattr(driver, "execute_cdp_cmd"):
        raise CDPError("active driver does not support CDP (non-Chromium browser?)")
    return send_devtools(driver.execute_cdp_cmd, method, params)


def playwright_cdp(method: str, params: dict[str, Any] | None = None) -> Any:
    """
    在當前 Playwright page 執行 CDP 命令
    Issue a CDP command via the active Playwright page (cached session per page).
    """
    web_runner_logger.info(f"playwright_cdp: {method}")
    page = playwright_wrapper_instance.page
    session = _pw_cdp_sessions.get(page)
    if session is None:
        try:
            session = playwright_wrapper_instance.context.new_cdp_session(page)
        except Exception as error:
            raise CDPError(f"failed to open CDP session (Chromium only): {error!r}") from error
        _pw_cdp_sessions[page] = session
    return send_devtools(session.send, method, params)


def reset_playwright_cdp_sessions() -> None:
    """Drop cached Playwright CDP sessions (e.g. after browser restart)."""
    _pw_cdp_sessions.clear()
