"""
The cookie and extra-header commands of one action file act the same with ``--backend selenium`` and ``playwright``.

One list of Selenium commands runs in a real headless Chrome through Selenium, and its translation in a real
headless Chromium through Playwright, against two sites of one loopback server (``127.0.0.1`` and
``localhost``). It skips when Playwright, its Chromium or Chrome is not available (CI installs neither).
"""
import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

pytest.importorskip("playwright.sync_api", reason="Playwright is optional")

from je_web_runner.utils.executor.action_executor import Executor  # noqa: E402
from je_web_runner.utils.sel_to_pw.backend_translate import translate_for_backend  # noqa: E402
from je_web_runner.webdriver.playwright_wrapper import playwright_wrapper_instance  # noqa: E402
from je_web_runner.webdriver.webdriver_wrapper import webdriver_wrapper_instance  # noqa: E402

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


class TestCookiesAndHeadersOnBothBackends(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        server = ThreadingHTTPServer(("127.0.0.1", 0), _Echo)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        cls.addClassCleanup(thread.join, 10)
        cls.addClassCleanup(server.server_close)
        cls.addClassCleanup(server.shutdown)
        port = server.server_address[1]
        cls.first, cls.second = f"http://127.0.0.1:{port}", f"http://localhost:{port}"
        try:
            webdriver_wrapper_instance.set_driver("chrome", options=["--headless=new"])
        except Exception as error:  # pylint: disable=broad-exception-caught  # whatever keeps Chrome from starting
            raise unittest.SkipTest(f"Chrome is not available: {error!r}") from error
        cls.addClassCleanup(webdriver_wrapper_instance.quit)
        try:
            playwright_wrapper_instance.launch(browser="chromium", headless=True)
        except Exception as error:  # pylint: disable=broad-exception-caught  # its browser may not be installed
            raise unittest.SkipTest(f"Chromium for Playwright is not available: {error!r}") from error
        cls.addClassCleanup(playwright_wrapper_instance.quit)

    def _both(self, *actions):
        """The results of ``actions`` on Selenium and of their translation on Playwright."""
        start = [["WR_to_url", {"url": f"{site}{path}"}] for site in (self.first, self.second)
                 for path in ("/set", "/other")]
        script = [*start, *actions]
        return [list(Executor().execute_action(steps).values())[len(start):]
                for steps in (script, translate_for_backend(script, "playwright"))]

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


if __name__ == "__main__":
    unittest.main()
