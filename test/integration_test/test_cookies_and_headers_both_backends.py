"""
The cookie and extra-header commands of one action file act the same with ``--backend selenium`` and ``playwright``.

A list written for one backend runs in its real headless browser, and its translation in the other's, against
two sites of one loopback server (``127.0.0.1`` and ``localhost``). It skips when Playwright, its Chromium or
Chrome is not available (CI installs neither).
"""
import json
import tempfile
import unittest
from http.server import BaseHTTPRequestHandler
from pathlib import Path

import pytest

pytest.importorskip("playwright.sync_api", reason="Playwright is optional")

from je_web_runner.webdriver.playwright_wrapper import playwright_wrapper_instance  # noqa: E402
from je_web_runner.webdriver.webdriver_wrapper import webdriver_wrapper_instance  # noqa: E402

from ._both_backends import BothBackends, run  # noqa: E402

_SENT = ("Cookie", "X-First", "X-Second")


class _Echo(BaseHTTPRequestHandler):
    """Sets three cookies on ``/set`` and answers with the request headers of interest."""

    def do_GET(self):  # noqa: N802  # the name http.server calls
        """Answer with the headers the browser sent, as the text of the page."""
        sent = {name: self.headers[name] for name in _SENT if self.headers[name]}
        frame = "<iframe id=inner src=/other></iframe>" if self.path == "/frame" else ""
        body = f"<!DOCTYPE html><title>Echo</title><pre id=sent>{json.dumps(sent)}</pre>{frame}".encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        if self.path == "/set":
            for cookie in ("sid=1; Path=/", "pref=2; Path=/", "area=3; Path=/other"):
                self.send_header("Set-Cookie", cookie)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):  # noqa: A002  # pylint: disable=redefined-builtin  # http.server's name
        """Keep the test output quiet."""


def _names(cookies):
    return sorted(cookie["name"] for cookie in cookies)


def _sent(html):
    return json.loads(html.split("<pre id=\"sent\">")[1].split("</pre>")[0])


class TestCookiesAndHeadersOnBothBackends(BothBackends):

    handler = _Echo

    def _both(self, *actions, written_for="selenium"):
        """The results of ``actions`` on Selenium and on Playwright, with three cookies set on each site."""
        prefix = "WR_" if written_for == "selenium" else "WR_pw_"
        start = [[f"{prefix}to_url", {"url": f"{site}{path}"}] for site in (self.first, self.second)
                 for path in ("/set", "/other")]
        return [results[len(start):] for results in self.on_both([*start, *actions], written_for)]

    def _jar(self):
        """The cookie names each site still gets, read in the browsers themselves."""
        chrome = webdriver_wrapper_instance.current_webdriver.execute_cdp_cmd("Network.getAllCookies", {})["cookies"]
        return [sorted((cookie["domain"], cookie["name"]) for cookie in cookies)
                for cookies in (chrome, playwright_wrapper_instance.context.cookies())]

    def test_reading_gives_the_cookies_of_the_page(self):
        selenium, playwright = self._both(["WR_get_cookies"], ["WR_get_cookie", {"name": "area"}],
                                          ["WR_to_url", {"url": f"{self.first}/"}],
                                          ["WR_get_cookies"], ["WR_get_cookie", {"name": "area"}])
        self.assertEqual(_names(selenium[0]), ["area", "pref", "sid"])
        self.assertEqual(_names(playwright[0]), _names(selenium[0]))
        self.assertEqual({cookie["domain"] for cookie in playwright[0]}, {"localhost"})
        self.assertEqual(playwright[1]["domain"], selenium[1]["domain"])
        self.assertEqual(_names(playwright[3]), _names(selenium[3]))
        self.assertIsNone(selenium[4])
        self.assertIsNone(playwright[4])

    def test_in_a_frame_they_are_those_of_the_frame(self):
        selenium, playwright = self._both(["WR_to_url", {"url": f"{self.second}/frame"}], ["WR_get_cookies"],
                                          ["WR_iframe_switch_chain", {"selectors": ["#inner"]}], ["WR_get_cookies"])
        self.assertEqual([_names(selenium[1]), _names(selenium[-1])], [["pref", "sid"], ["area", "pref", "sid"]])
        self.assertEqual([_names(playwright[1]), _names(playwright[-1])],
                         [_names(selenium[1]), _names(selenium[-1])])

    def test_deleting_leaves_the_other_site_alone(self):
        self._both(["WR_delete_cookie", {"name": "sid"}])
        selenium, playwright = self._jar()
        self.assertIn(("127.0.0.1", "sid"), selenium)
        self.assertNotIn(("localhost", "sid"), selenium)
        self.assertEqual(playwright, selenium)

    def test_deleting_all_deletes_those_of_the_page(self):
        self._both(["WR_to_url", {"url": f"{self.second}/"}], ["WR_delete_all_cookies"])
        selenium, playwright = self._jar()
        self.assertEqual(selenium, [("127.0.0.1", "area"), ("127.0.0.1", "pref"), ("127.0.0.1", "sid"),
                                    ("localhost", "area")])
        self.assertEqual(playwright, selenium)

    def test_the_last_extra_headers_replace_those_before(self):
        selenium, playwright = self._both(
            ["WR_delete_all_cookies"],
            ["WR_set_extra_http_headers", {"headers": {"X-First": "1"}}],
            ["WR_set_extra_http_headers", {"headers": {"X-Second": "2"}}],
            ["WR_to_url", {"url": f"{self.second}/headers"}])
        self.assertEqual(len(selenium), len(playwright))
        sources = (webdriver_wrapper_instance.current_webdriver.page_source, playwright_wrapper_instance.page.content())
        chrome, chromium = (_sent(source) for source in sources)
        self.assertEqual(chrome, {"X-Second": "2"})
        self.assertEqual(chromium, chrome)

    def test_playwright_commands_reach_every_site_on_selenium_too(self):
        selenium, playwright = self._both(
            ["WR_pw_get_cookies"], ["WR_pw_get_cookie", {"name": "sid"}], ["WR_pw_delete_cookie", {"name": "sid"}],
            ["WR_pw_get_cookies"], written_for="playwright")
        for results in (selenium, playwright):
            self.assertEqual(_names(results[0]), ["area", "area", "pref", "pref", "sid", "sid"])
            self.assertEqual(results[1]["value"], "1")
            self.assertEqual(_names(results[3]), ["area", "area", "pref", "pref"])
        self._both(["WR_pw_clear_cookies"], written_for="playwright")
        self.assertEqual(self._jar(), [[], []])

    def test_playwright_adds_a_cookie_for_a_site_that_is_not_open(self):
        cookies = [{"name": "far", "value": "1", "domain": "example.test", "path": "/"},
                   {"name": "near", "value": "2", "url": f"{self.first}/"}]
        self._both(["WR_pw_clear_cookies"], ["WR_pw_add_cookies", {"cookies": cookies}], written_for="playwright")
        selenium, playwright = self._jar()
        self.assertEqual(selenium, [("127.0.0.1", "near"), ("example.test", "far")])
        self.assertEqual(playwright, selenium)

    def test_playwright_adds_headers_to_those_before(self):
        self._both(["WR_pw_set_extra_http_headers", {"headers": {"X-First": "1"}, "replace": True}],
                   ["WR_pw_set_extra_http_headers", {"headers": {"X-Second": "2"}}],
                   ["WR_pw_clear_cookies"], ["WR_pw_to_url", {"url": f"{self.second}/headers"}],
                   written_for="playwright")
        sources = (webdriver_wrapper_instance.current_webdriver.page_source, playwright_wrapper_instance.page.content())
        self.assertEqual([_sent(source) for source in sources], [{"X-First": "1", "X-Second": "2"}] * 2)

    def test_a_cookie_file_of_one_backend_loads_on_the_other(self):
        with tempfile.TemporaryDirectory() as folder:
            for saver, loader in (("WR", "WR_pw"), ("WR_pw", "WR")):
                path = str(Path(folder) / f"{saver}.json")
                every = {"WR": {"all_sites": True}, "WR_pw": {}}
                with self.subTest(saver=saver):
                    self._both()
                    run([[f"{saver}_save_cookies", [path], every[saver]], [f"{loader}_clear_cookies"]
                         if loader == "WR_pw" else ["WR_delete_all_cookies", {"all_sites": True}]])
                    loaded, = run([[f"{loader}_load_cookies", [path], every[loader]]])
                    self.assertEqual(loaded, 6)
                    selenium, playwright = self._jar()
                    self.assertEqual(selenium, playwright)

    def test_loading_skips_the_cookies_of_another_site(self):
        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder) / "cookies.json")
            selenium, playwright = self._both(
                ["WR_save_cookies", [path]], ["WR_delete_all_cookies"], ["WR_load_cookies", [path]],
                ["WR_to_url", {"url": f"{self.first}/other"}], ["WR_load_cookies", [path]])
        self.assertEqual([selenium[2], selenium[4]], [3, 0])
        self.assertEqual([playwright[2], playwright[4]], [3, 0])


if __name__ == "__main__":
    unittest.main()
