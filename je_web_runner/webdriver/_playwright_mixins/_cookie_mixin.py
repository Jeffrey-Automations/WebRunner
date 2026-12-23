"""Context 的 cookies / The cookies of the context."""
from __future__ import annotations

from urllib.parse import urlsplit

from je_web_runner.webdriver._playwright_mixins._common import recorded
from je_web_runner.webdriver._playwright_mixins._host import _PlaywrightHost
from je_web_runner.webdriver.cookie_fields import (
    belongs_to_host,
    devtools_cookie,
    read_cookie_file,
    selenium_cookie,
    write_cookie_file,
)


class _CookieMixin(_PlaywrightHost):
    """讀寫、刪除 cookies 與存成檔案 / Reading, adding and deleting cookies, and cookie files.

    The commands act on the whole context; with ``current_page_only`` on the current page's cookies, which
    is what Selenium's do.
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
    def save_cookies(self, path: str, current_page_only: bool = False) -> str:
        """
        把 cookies 寫入 JSON 檔（與 Selenium 的 ``WR_save_cookies`` 同格式）
        Write the context's cookies, or with ``current_page_only`` those of the current page, to ``path``
        and return ``path``. ``WR_load_cookies`` reads the file as well.
        """
        write_cookie_file(path, [selenium_cookie(cookie) for cookie in self.get_cookies(current_page_only)])
        return path

    @recorded()
    def load_cookies(self, path: str, current_page_only: bool = False) -> int:
        """
        Add the cookies of a file saved by either backend to the context; returns how many. With
        ``current_page_only`` those the current page's site may not set are skipped, as on Selenium.
        """
        cookies = read_cookie_file(path)
        if current_page_only:
            host = urlsplit(self._target.url).hostname or ""
            cookies = [{"domain": host, **cookie} for cookie in cookies if belongs_to_host(cookie, host)]
        if cookies:
            self.context.add_cookies([devtools_cookie(cookie) for cookie in cookies])
        return len(cookies)
