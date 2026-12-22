"""One loopback server, one headless Chrome through Selenium and one headless Chromium through Playwright."""
import threading
import unittest
from http.server import ThreadingHTTPServer

from je_web_runner.utils.executor.action_executor import Executor
from je_web_runner.utils.sel_to_pw.backend_translate import translate_for_backend
from je_web_runner.webdriver.playwright_wrapper import playwright_wrapper_instance
from je_web_runner.webdriver.webdriver_wrapper import webdriver_wrapper_instance


class QuietServer(ThreadingHTTPServer):
    """A browser that is closed drops its connections; that is no error of the test."""

    def handle_error(self, request, client_address):
        """Keep the test output quiet."""


def run(actions):
    """The result of each action, in order; an action that fails ends the test."""
    return list(Executor().execute_action(actions).values())


class BothBackends(unittest.TestCase):
    """
    Starts the server (``handler``) and both browsers once for the class. ``first`` and ``second`` are two
    sites of the one server. The class skips when either browser is not available (CI installs neither).
    """

    handler: type

    @classmethod
    def setUpClass(cls):
        server = QuietServer(("127.0.0.1", 0), cls.handler)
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

    @staticmethod
    def on_both(script, written_for="selenium"):
        """
        Run ``script`` on the backend it is written for and its translation on the other one; returns the
        results on Selenium, then those on Playwright.
        """
        if written_for == "selenium":
            return run(script), run(translate_for_backend(script, "playwright"))
        return run(translate_for_backend(script, "selenium")), run(script)
