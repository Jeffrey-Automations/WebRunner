"""Cookies / origin-storage 相關方法 / Cookie and origin storage methods."""
from __future__ import annotations

from typing import Any

from je_web_runner.utils.exception.exceptions import WebRunnerException
from je_web_runner.utils.logging.loggin_instance import web_runner_logger
from je_web_runner.utils.test_record.test_record_class import record_action_to_list
from je_web_runner.utils.test_record.wrapper_failures import settle_wrapper_failure
from je_web_runner.webdriver._wrapper_mixins._base import _WrapperBase
from je_web_runner.webdriver.cookie_fields import (
    devtools_cookie,
    read_cookie_file,
    selenium_cookie,
    write_cookie_file,
)


class _CookieMixin(_WrapperBase):
    """Cookie 操作與 session 持久化 / Cookie operations and session persistence.

    WebDriver's own cookie commands reach the current page's cookies only. With ``all_sites`` the methods
    here act on every cookie of the browser through its DevTools, so that needs a Chromium browser.
    """

    def _cookie_devtools(self, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        send = getattr(self.current_webdriver, "execute_cdp_cmd", None)
        if send is None:
            raise WebRunnerException("all_sites needs a running Chromium browser: WebDriver itself reaches "
                                     "the current page's cookies only")
        return send(method, params or {})

    def _read_cookies(self, all_sites: bool) -> list[dict]:
        if all_sites:
            return [selenium_cookie(cookie) for cookie in self._cookie_devtools("Storage.getCookies")["cookies"]]
        return self.current_webdriver.get_cookies()

    def _put_cookie(self, cookie_dict: dict, all_sites: bool) -> None:
        if not all_sites:
            self.current_webdriver.add_cookie(cookie_dict)
        elif not self._cookie_devtools("Network.setCookie", devtools_cookie(cookie_dict)).get("success"):
            raise WebRunnerException(f"the browser did not accept the cookie {cookie_dict.get('name')!r}")

    def _delete_everywhere(self, name: str) -> None:
        for cookie in self._cookie_devtools("Storage.getCookies")["cookies"]:
            if cookie["name"] == name:
                which = {key: cookie[key] for key in ("name", "domain", "path", "partitionKey") if key in cookie}
                self._cookie_devtools("Network.deleteCookies", which)

    def get_cookies(self, all_sites: bool = False) -> list[dict] | None:
        """
        取得當前頁面的所有 cookies（``all_sites`` 時為瀏覽器的全部 cookies）
        Get all cookies from the current page, or with ``all_sites`` every cookie of the browser

        :return: cookies 清單，每個 cookie 是 dict
                 list of cookies, each cookie is a dict
        """
        web_runner_logger.info("WebDriverWrapper get_cookies")
        try:
            value = self._read_cookies(all_sites)
            record_action_to_list("webdriver wrapper get_cookies", None, None)
            return value
        except Exception as error:  # pylint: disable=broad-exception-caught  # recorded; the executor decides
            web_runner_logger.error(f"WebDriverWrapper get_cookies, failed: {error!r}")
            record_action_to_list("webdriver wrapper get_cookies", None, error)
            settle_wrapper_failure(error)
            return None

    def get_cookie(self, name: str, all_sites: bool = False) -> dict | None:
        """
        取得指定名稱的 cookie
        Get a cookie of the current page by name, or with ``all_sites`` the browser's first of that name

        :param name: cookie 名稱 / cookie name
        :return: cookie dict
        """
        web_runner_logger.info(f"WebDriverWrapper get_cookie, name: {name}")
        param = locals()
        try:
            if all_sites:
                value = next((cookie for cookie in self._read_cookies(True) if cookie["name"] == name), None)
            else:
                value = self.current_webdriver.get_cookie(name)
            record_action_to_list("webdriver wrapper get_cookie", param, None)
            return value
        except Exception as error:  # pylint: disable=broad-exception-caught  # recorded; the executor decides
            web_runner_logger.error(f"WebDriverWrapper get_cookie, name: {name}, failed: {error!r}")
            record_action_to_list("webdriver wrapper get_cookie", param, error)
            settle_wrapper_failure(error)
            return None

    def add_cookie(self, cookie_dict: dict, all_sites: bool = False) -> None:
        """
        新增 cookie 到當前頁面
        Add a cookie to the current page, or with ``all_sites`` to the site its ``domain`` (or ``url``)
        names, which does not have to be open

        :param cookie_dict: cookie dict，例如 {"name": "session", "value": "12345"}
        """
        web_runner_logger.info(f"WebDriverWrapper add_cookie, cookie_dict: {cookie_dict}")
        param = locals()
        try:
            self._put_cookie(cookie_dict, all_sites)
            record_action_to_list("webdriver wrapper add_cookie", param, None)
        except Exception as error:  # pylint: disable=broad-exception-caught  # recorded; the executor decides
            web_runner_logger.error(
                f"WebDriverWrapper add_cookie, cookie_dict: {cookie_dict}, failed: {error!r}"
            )
            record_action_to_list("webdriver wrapper add_cookie", param, error)
            settle_wrapper_failure(error)

    def delete_cookie(self, name: str, all_sites: bool = False) -> None:
        """
        刪除指定名稱的 cookie
        Delete a cookie of the current page by name, or with ``all_sites`` every site's cookie of that name

        :param name: cookie 名稱 / cookie name
        """
        web_runner_logger.info(f"WebDriverWrapper delete_cookie, name: {name}")
        param = locals()
        try:
            if all_sites:
                self._delete_everywhere(name)
            else:
                self.current_webdriver.delete_cookie(name)
            record_action_to_list("webdriver wrapper delete_cookie", param, None)
        except Exception as error:  # pylint: disable=broad-exception-caught  # recorded; the executor decides
            web_runner_logger.error(f"WebDriverWrapper delete_cookie, name: {name}, failed: {error!r}")
            record_action_to_list("webdriver wrapper delete_cookie", param, error)
            settle_wrapper_failure(error)

    def delete_all_cookies(self, all_sites: bool = False) -> None:
        """
        刪除當前頁面的所有 cookies
        Delete all cookies from the current page, or with ``all_sites`` every cookie of the browser
        """
        web_runner_logger.info("WebDriverWrapper delete_all_cookies")
        try:
            if all_sites:
                self._cookie_devtools("Storage.clearCookies")
            else:
                self.current_webdriver.delete_all_cookies()
            record_action_to_list("webdriver wrapper delete_all_cookies", None, None)
        except Exception as error:  # pylint: disable=broad-exception-caught  # recorded; the executor decides
            web_runner_logger.error(f"WebDriverWrapper delete_all_cookies, failed: {error!r}")
            record_action_to_list("webdriver wrapper delete_all_cookies", None, error)
            settle_wrapper_failure(error)

    def save_cookies(self, file_path: str, all_sites: bool = False) -> bool:
        """
        將當前頁面的 cookies 序列化為 JSON 並寫入檔案 (用於 session reuse)。
        Serialize current-page cookies to JSON and write to file (for session reuse).

        注意 / Note: 僅儲存當前頁面的 cookies；要儲存所有網站的請用 ``all_sites``。
        Only stores the cookies of the current page; ``all_sites`` stores those of every site.

        :param file_path: 目標 JSON 檔案路徑 / target JSON path
        :return: 是否成功 / True if saved
        """
        web_runner_logger.info(f"WebDriverWrapper save_cookies, file_path: {file_path}")
        param = locals()
        try:
            write_cookie_file(file_path, self._read_cookies(all_sites) or [])
            record_action_to_list("webdriver wrapper save_cookies", param, None)
            return True
        except Exception as error:  # pylint: disable=broad-exception-caught  # recorded; the executor decides
            web_runner_logger.error(f"WebDriverWrapper save_cookies failed: {error!r}")
            record_action_to_list("webdriver wrapper save_cookies", param, error)
            settle_wrapper_failure(error)
            return False

    def load_cookies(self, file_path: str, all_sites: bool = False) -> int:
        """
        從 JSON 檔讀回 cookies 並逐筆套用 (恢復先前的登入態)。
        Load cookies from a JSON file and add them one by one (restore login state).

        注意 / Note: 必須先 ``to_url`` 到對應 domain，否則 ``add_cookie`` 會拋出。
        Must navigate (``to_url``) to a matching domain first; ``add_cookie`` raises otherwise.
        With ``all_sites`` each cookie goes to its own site and no page has to be open.

        :param file_path: 來源 JSON 檔案路徑 / source JSON path
        :return: 成功套用的 cookie 數量；失敗 (例如 domain 不符) 會略過該筆
                 Number of cookies successfully added; mismatches are skipped
        """
        web_runner_logger.info(f"WebDriverWrapper load_cookies, file_path: {file_path}")
        param = locals()
        try:
            added = 0
            for cookie in read_cookie_file(file_path):
                try:
                    self._put_cookie(cookie, all_sites)
                    added += 1
                except Exception as add_error:  # pylint: disable=broad-exception-caught  # skipped cookie is logged
                    web_runner_logger.warning(
                        f"WebDriverWrapper load_cookies skipped cookie "
                        f"{cookie.get('name')!r}: {add_error!r}"
                    )
            record_action_to_list("webdriver wrapper load_cookies", param, None)
            return added
        except Exception as error:  # pylint: disable=broad-exception-caught  # recorded; the executor decides
            web_runner_logger.error(f"WebDriverWrapper load_cookies failed: {error!r}")
            record_action_to_list("webdriver wrapper load_cookies", param, error)
            settle_wrapper_failure(error)
            return 0

    def clear_origin_storage(self, origin: str) -> None:
        """
        透過 CDP ``Storage.clearDataForOrigin`` 一次清掉指定 origin 的所有儲存
        (cookies + localStorage + IndexedDB + cache + service workers...)。
        Clear every storage type for an origin via CDP ``Storage.clearDataForOrigin``
        (cookies + localStorage + IndexedDB + cache + service workers + ...).

        :param origin: 完整 origin，例如 ``"https://example.com"``
                       Full origin, e.g. ``"https://example.com"``
        """
        self.execute_cdp_cmd(
            "Storage.clearDataForOrigin",
            {
                "origin": origin,
                "storageTypes": "all",
            },
        )
