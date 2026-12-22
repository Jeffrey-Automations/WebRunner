"""Cookie、截圖、等待、viewport、網路 route / Cookies, screenshots, waits, viewport, routes."""
from __future__ import annotations

import base64
from typing import Any

from je_web_runner.utils.logging.loggin_instance import web_runner_logger
from je_web_runner.webdriver._playwright_mixins._common import check_fields, recorded
from je_web_runner.webdriver._playwright_mixins._host import _PlaywrightHost


class _StateMixin(_PlaywrightHost):
    """Cookie、截圖、等待條件、viewport 與網路 route 模擬。

    Cookies, screenshots, wait conditions, viewport size and network route
    mocking.
    """

    def get_cookies(self, current_page_only: bool = False) -> list[dict]:
        """
        Every cookie of the context, as a list of dicts; with ``current_page_only`` those sent to the
        address of the current page (or of the selected frame), which is what Selenium gives.
        """
        return self.context.cookies(self._target.url) if current_page_only else self.context.cookies()

    @recorded(hidden=("cookies",))
    def add_cookies(self, cookies: list[dict]) -> None:
        """Add ``cookies`` (a list of cookie dicts) to the context."""
        self.context.add_cookies(cookies)

    @recorded()
    def clear_cookies(self, current_page_only: bool = False) -> None:
        """Delete every cookie of the context, or with ``current_page_only`` those of the current page."""
        if not current_page_only:
            self.context.clear_cookies()
            return
        for cookie in self.get_cookies(current_page_only=True):
            self._clear_one(cookie)

    def _clear_one(self, cookie: dict) -> None:
        """Delete exactly ``cookie``: others of its name may belong to another site or path."""
        self.context.clear_cookies(name=cookie["name"], domain=cookie["domain"], path=cookie["path"])

    def get_cookie(self, name: str, current_page_only: bool = False) -> dict | None:
        """The first cookie called ``name`` in the context (or of the current page), or None."""
        return next((cookie for cookie in self.get_cookies(current_page_only) if cookie.get("name") == name), None)

    @recorded()
    def delete_cookie(self, name: str, current_page_only: bool = False) -> None:
        """
        Delete every cookie called ``name`` in the context, or with ``current_page_only`` those of the
        current page (Playwright 1.43+ filters by name).
        """
        if not current_page_only:
            self.context.clear_cookies(name=name)
            return
        for cookie in self.get_cookies(current_page_only=True):
            if cookie["name"] == name:
                self._clear_one(cookie)

    @recorded()
    def check_current_page(self, check_dict: dict[str, Any]) -> None:
        """
        斷言目前頁面的欄位（``title``、``url`` / ``current_url``、``viewport_size``、``page_count``）
        Assert fields of the current page; raises ``WebRunnerAssertException`` on a
        mismatch or an unknown field. The Playwright twin of ``WR_check_current_webdriver``.
        """
        getters = {
            "title": self.page.title,
            "url": lambda: self.page.url,
            "current_url": lambda: self.page.url,
            "viewport_size": lambda: self.page.viewport_size,
            "page_count": lambda: len(self._pages),
        }
        check_fields(getters, check_dict, "page")

    # ----- screenshots -------------------------------------------------

    @recorded()
    def screenshot(self, path: str, full_page: bool = False) -> str:
        """Save a screenshot of the page to ``path`` (the whole page with ``full_page``); returns ``path``."""
        self.page.screenshot(path=path, full_page=full_page)
        return path

    def screenshot_bytes(self, full_page: bool = False) -> bytes:
        """The page screenshot as image bytes (the whole scrollable page with ``full_page``)."""
        return self.page.screenshot(full_page=full_page)

    def screenshot_base64(self, full_page: bool = False) -> str:
        """The page screenshot as a base64 PNG string."""
        return base64.b64encode(self.page.screenshot(full_page=full_page)).decode("ascii")

    @recorded()
    def print_page(self, file_path: str) -> str:
        """Save the page as PDF (Chromium, headless only: a Playwright limit)."""
        self.page.pdf(path=file_path)
        return file_path

    # ----- waits -------------------------------------------------------

    @recorded()
    def wait_for_selector(self, selector: str, timeout: float | None = None, state: str = "visible",
                          make_current: bool = False):
        """
        Wait until an element matching ``selector`` reaches ``state``; ``timeout`` is in milliseconds.
        With ``make_current`` the element waited for becomes the current element (for ``hidden`` and
        ``detached`` there is none, and the current element stays as it is).
        """
        options = {"state": state} if timeout is None else {"state": state, "timeout": timeout}
        element = self._target.wait_for_selector(selector, **options)
        if make_current and element is not None:
            self.element_wrapper.current_element = element
        return element

    @recorded()
    def wait_for_load_state(self, state: str = "load", timeout: float | None = None) -> None:
        """Wait until the page reaches the load state ``state``; ``timeout`` is in milliseconds."""
        if timeout is None:
            self.page.wait_for_load_state(state)
        else:
            self.page.wait_for_load_state(state, timeout=timeout)

    @recorded()
    def wait_for_timeout(self, timeout_ms: float) -> None:
        """Pause for ``timeout_ms`` milliseconds."""
        self.page.wait_for_timeout(timeout_ms)

    @recorded()
    def wait_for_url(self, url: str, timeout: float | None = None) -> None:
        """Wait until the page has navigated to ``url``; ``timeout`` is in milliseconds."""
        if timeout is None:
            self.page.wait_for_url(url)
        else:
            self.page.wait_for_url(url, timeout=timeout)

    # ----- viewport / window ------------------------------------------

    @recorded()
    def set_viewport_size(self, width: int, height: int) -> None:
        """Resize the page's viewport to ``width`` x ``height`` pixels."""
        self.page.set_viewport_size({"width": width, "height": height})

    def viewport_size(self) -> dict | None:
        """The page's viewport as ``{width, height}``, or None when it has none."""
        return self.page.viewport_size

    @recorded()
    def route_mock(self, url_pattern: str, response: dict) -> None:
        """
        將符合 ``url_pattern`` 的請求以 stub 回應
        Stub network requests matching ``url_pattern`` with a static response.

        ``response`` 支援 keys: ``status`` (int), ``body`` (str/bytes),
        ``headers`` (dict), ``content_type`` (str)。
        """
        web_runner_logger.info(f"playwright route_mock: {url_pattern}")
        fulfill_kwargs = {
            "status": response.get("status", 200),
            "body": response.get("body", ""),
            "headers": response.get("headers", {}),
        }
        if "content_type" in response:
            fulfill_kwargs["content_type"] = response["content_type"]

        def _handler(route, _request):
            route.fulfill(**fulfill_kwargs)

        self.page.route(url_pattern, _handler)

    @recorded()
    def route_mock_json(self, url_pattern: str, json_data: Any, status: int = 200) -> None:
        """JSON 便捷版本 / Convenience for JSON responses."""
        import json as _json

        self.route_mock(
            url_pattern,
            {
                "status": status,
                "body": _json.dumps(json_data),
                "headers": {"Content-Type": "application/json"},
                "content_type": "application/json",
            },
        )

    @recorded()
    def route_unmock(self, url_pattern: str) -> None:
        """Remove a specific route handler (Playwright will fall through to network)."""
        self.page.unroute(url_pattern)

    @recorded()
    def route_clear(self) -> None:
        """Remove all route handlers on the current page."""
        self.page.unroute_all()
