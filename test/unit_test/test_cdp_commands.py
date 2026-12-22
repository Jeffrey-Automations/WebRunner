import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, call, patch

from je_web_runner.utils.cdp.cdp_commands import (
    CDPError,
    playwright_cdp,
    reset_playwright_cdp_sessions,
    selenium_cdp,
)
from je_web_runner.webdriver.devtools import NETWORK_SETTINGS, send_devtools
from je_web_runner.webdriver.webdriver_wrapper import WebDriverWrapper


class TestSeleniumCDP(unittest.TestCase):

    def test_no_driver_raises(self):
        with patch("je_web_runner.utils.cdp.cdp_commands.webdriver_wrapper_instance") as wrapper:
            wrapper.current_webdriver = None
            with self.assertRaises(CDPError):
                selenium_cdp("Network.enable")

    def test_non_cdp_driver_raises(self):
        with patch("je_web_runner.utils.cdp.cdp_commands.webdriver_wrapper_instance") as wrapper:
            driver = object()  # no execute_cdp_cmd
            wrapper.current_webdriver = driver
            with self.assertRaises(CDPError):
                selenium_cdp("Network.enable")

    def test_dispatches_to_driver(self):
        with patch("je_web_runner.utils.cdp.cdp_commands.webdriver_wrapper_instance") as wrapper:
            driver = MagicMock()
            wrapper.current_webdriver = driver
            driver.execute_cdp_cmd.return_value = {"ok": True}
            self.assertEqual(selenium_cdp("Network.enable", {"a": 1}), {"ok": True})
            driver.execute_cdp_cmd.assert_called_once_with("Network.enable", {"a": 1})


class TestNetworkSettings(unittest.TestCase):
    """Chrome ignores these settings while the Network domain is disabled, and still answers with success."""

    def test_the_domain_is_enabled_first(self):
        for method in sorted(NETWORK_SETTINGS):
            with self.subTest(method=method):
                send = MagicMock(side_effect=[{}, {"done": True}])
                self.assertEqual(send_devtools(send, method, {"a": 1}), {"done": True})
                self.assertEqual(send.call_args_list, [call("Network.enable", {}), call(method, {"a": 1})])

    def test_other_commands_go_alone(self):
        send = MagicMock()
        send_devtools(send, "Page.bringToFront")
        send.assert_called_once_with("Page.bringToFront", {})

    def test_every_sender_enables_it(self):
        driver, session = MagicMock(), MagicMock()
        wrapper = WebDriverWrapper()
        wrapper.current_webdriver = driver
        with patch("je_web_runner.utils.cdp.cdp_commands.webdriver_wrapper_instance", wrapper), \
                patch("je_web_runner.utils.cdp.cdp_commands.playwright_wrapper_instance") as playwright:
            playwright.page = MagicMock()
            playwright.context.new_cdp_session.return_value = session
            for send, sent in ((wrapper.execute_cdp_cmd, driver.execute_cdp_cmd),
                               (selenium_cdp, driver.execute_cdp_cmd), (playwright_cdp, session.send)):
                with self.subTest(sender=send):
                    sent.reset_mock()
                    send("Network.setCacheDisabled", {"cacheDisabled": True})
                    self.assertEqual([item.args[0] for item in sent.call_args_list],
                                     ["Network.enable", "Network.setCacheDisabled"])


class _Page:
    """A page as the session cache sees it: an object that can go away."""


class TestPlaywrightCDP(unittest.TestCase):

    def setUp(self):
        reset_playwright_cdp_sessions()

    def test_creates_and_caches_session(self):
        with patch("je_web_runner.utils.cdp.cdp_commands.playwright_wrapper_instance") as wrapper:
            page = MagicMock(name="page")
            wrapper.page = page
            session = MagicMock()
            session.send.return_value = {"x": 1}
            wrapper.context.new_cdp_session.return_value = session
            self.assertEqual(playwright_cdp("Page.enable"), {"x": 1})
            self.assertEqual(playwright_cdp("Page.enable"), {"x": 1})
            wrapper.context.new_cdp_session.assert_called_once_with(page)

    def test_a_new_page_never_gets_the_session_of_one_that_is_gone(self):
        opened = []
        context = SimpleNamespace(new_cdp_session=lambda page: opened.append(type(page)) or MagicMock())
        for count in range(1, 21):  # the interpreter soon gives a new object the address of an old one
            browser = SimpleNamespace(context=context, page=_Page())
            with patch("je_web_runner.utils.cdp.cdp_commands.playwright_wrapper_instance", browser):
                playwright_cdp("Page.enable")
            self.assertEqual(len(opened), count)

    def test_session_open_failure_wrapped(self):
        with patch("je_web_runner.utils.cdp.cdp_commands.playwright_wrapper_instance") as wrapper:
            wrapper.page = MagicMock()
            wrapper.context.new_cdp_session.side_effect = RuntimeError("firefox")
            with self.assertRaises(CDPError):
                playwright_cdp("Page.enable")


if __name__ == "__main__":
    unittest.main()
