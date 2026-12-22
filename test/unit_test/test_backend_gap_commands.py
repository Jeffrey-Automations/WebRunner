"""The options that let a command of one backend do what its twin on the other one does."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from je_web_runner.element.web_element_wrapper import web_element_wrapper
from je_web_runner.utils.dom_traversal.shadow_iframe import selenium_switch_iframe_chain
from je_web_runner.utils.exception.exceptions import WebRunnerException
from je_web_runner.utils.test_object.locator_file import save_locator
from je_web_runner.utils.test_object.test_object_record.test_object_record_class import test_object_record
from je_web_runner.webdriver import playwright_wrapper as pw_module
from je_web_runner.webdriver.cookie_fields import belongs_to_host, devtools_cookie, read_cookie_file, selenium_cookie
from je_web_runner.webdriver.playwright_element_wrapper import PlaywrightElementWrapper
from je_web_runner.webdriver.playwright_wrapper import PlaywrightWrapper
from je_web_runner.webdriver.webdriver_wrapper import WebDriverWrapper

_JAR = [{"name": "sid", "value": "1", "domain": "a.test", "path": "/", "expires": -1, "size": 4},
        {"name": "sid", "value": "2", "domain": "b.test", "path": "/x", "expires": 9.5, "partitionKey": {"site": "c"}},
        {"name": "lang", "value": "en", "domain": "b.test", "path": "/", "expires": -1}]


def _selenium():
    wrapper = WebDriverWrapper()
    wrapper.current_webdriver = MagicMock()
    answers = {"Storage.getCookies": {"cookies": _JAR}, "Network.setCookie": {"success": True}}
    wrapper.current_webdriver.execute_cdp_cmd.side_effect = lambda method, _params: answers.get(method, {})
    return wrapper, wrapper.current_webdriver


def _playwright():
    page = MagicMock()
    page.url = "https://shop.a.test/cart"
    context = MagicMock()
    context.new_page.return_value = page
    runtime = MagicMock()
    runtime.chromium.launch.return_value.new_context.return_value = context
    factory = MagicMock()
    factory.start.return_value = runtime
    with patch.object(pw_module, "_require_playwright", return_value=MagicMock(return_value=factory)):
        wrapper = PlaywrightWrapper()
        wrapper.launch()
    return wrapper, context, page


class TestCookieFields(unittest.TestCase):

    def test_each_side_gets_its_own_names(self):
        self.assertEqual(selenium_cookie(_JAR[1]),
                         {"name": "sid", "value": "2", "domain": "b.test", "path": "/x", "expiry": 9})
        self.assertNotIn("expiry", selenium_cookie(_JAR[0]))
        given = {"name": "a", "value": "1", "domain": "x.test", "expiry": 9, "sameSite": None}
        self.assertEqual(devtools_cookie(given),
                         {"name": "a", "value": "1", "domain": "x.test", "path": "/", "expires": 9})
        self.assertEqual(devtools_cookie({"name": "a", "value": "1", "url": "https://x.test/"}),
                         {"name": "a", "value": "1", "url": "https://x.test/"})

    def test_a_site_may_set_its_own_cookies_and_its_parents(self):
        for domain, expected in (("a.test", True), (".a.test", True), ("shop.a.test", True), ("b.test", False),
                                 ("p.a.test", False), (None, True)):
            self.assertEqual(belongs_to_host({"domain": domain}, "shop.a.test"), expected, domain)

    def test_a_file_that_is_no_cookie_list_is_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "state.json"
            path.write_text('{"cookies": []}', encoding="utf-8")
            with self.assertRaises(WebRunnerException):
                read_cookie_file(str(path))


class TestSeleniumOnEverySite(unittest.TestCase):

    def test_reading_and_deleting(self):
        wrapper, driver = _selenium()
        self.assertEqual([cookie["value"] for cookie in wrapper.get_cookies(all_sites=True)], ["1", "2", "en"])
        self.assertEqual(wrapper.get_cookie("sid", all_sites=True)["domain"], "a.test")
        self.assertIsNone(wrapper.get_cookie("none", all_sites=True))
        wrapper.delete_cookie("sid", all_sites=True)
        sent = [call.args for call in driver.execute_cdp_cmd.call_args_list]
        self.assertEqual([params for method, params in sent if method == "Network.deleteCookies"],
                         [{"name": "sid", "domain": "a.test", "path": "/"},
                         {"name": "sid", "domain": "b.test", "path": "/x", "partitionKey": {"site": "c"}}])
        wrapper.delete_all_cookies(all_sites=True)
        driver.execute_cdp_cmd.assert_called_with("Storage.clearCookies", {})
        for method in ("get_cookies", "get_cookie", "delete_cookie", "delete_all_cookies"):
            getattr(driver, method).assert_not_called()

    def test_adding_reports_a_cookie_the_browser_refuses(self):
        wrapper, driver = _selenium()
        wrapper.add_cookie({"name": "a", "value": "1", "domain": "x.test", "expiry": 9}, all_sites=True)
        driver.execute_cdp_cmd.assert_called_once_with(
            "Network.setCookie", {"name": "a", "value": "1", "domain": "x.test", "path": "/", "expires": 9})
        driver.execute_cdp_cmd.side_effect = lambda *_args: {"success": False}
        with self.assertRaises(WebRunnerException):
            wrapper.add_cookie({"name": "a", "value": "1", "domain": "x.test"}, all_sites=True)

    def test_a_browser_without_devtools_is_named_as_the_reason(self):
        wrapper = WebDriverWrapper()
        wrapper.current_webdriver = MagicMock(spec=["get_cookies"])
        with self.assertRaisesRegex(WebRunnerException, "Chromium"):
            wrapper.get_cookies(all_sites=True)

    def test_a_saved_file_holds_every_site(self):
        wrapper, _driver = _selenium()
        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder) / "cookies.json")
            self.assertTrue(wrapper.save_cookies(path, all_sites=True))
            saved = json.loads(Path(path).read_text(encoding="utf-8"))
            self.assertEqual(saved, [selenium_cookie(item) for item in _JAR])
            self.assertEqual(wrapper.load_cookies(path, all_sites=True), 3)


class TestOtherSeleniumOptions(unittest.TestCase):

    def test_merged_headers_add_to_those_of_the_same_tab(self):
        wrapper, driver = _selenium()

        def sent():
            return driver.execute_cdp_cmd.call_args.args[1]["headers"]

        driver.current_window_handle = "one"
        wrapper.set_extra_http_headers({"X-A": "1"})
        wrapper.set_extra_http_headers({"X-B": "2"}, merge=True)
        self.assertEqual(sent(), {"X-A": "1", "X-B": "2"})
        driver.current_window_handle = "two"
        wrapper.set_extra_http_headers({"X-C": "3"}, merge=True)
        self.assertEqual(sent(), {"X-C": "3"})
        driver.current_window_handle = "one"
        wrapper.set_extra_http_headers({"X-D": "4"})
        wrapper.set_extra_http_headers({"X-E": "5"}, merge=True)
        self.assertEqual(sent(), {"X-D": "4", "X-E": "5"})

    def test_headers_a_browser_did_not_take_are_not_remembered(self):
        wrapper, driver = _selenium()
        driver.execute_cdp_cmd.side_effect = RuntimeError("closed")
        with self.assertRaises(RuntimeError):
            wrapper.set_extra_http_headers({"X-A": "1"})
        driver.execute_cdp_cmd.side_effect = None
        wrapper.set_extra_http_headers({"X-B": "2"}, merge=True)
        self.assertEqual(driver.execute_cdp_cmd.call_args.args[1], {"headers": {"X-B": "2"}})

    def test_a_wait_can_leave_the_current_element_alone(self):
        self.addCleanup(setattr, web_element_wrapper, "current_web_element", web_element_wrapper.current_web_element)
        web_element_wrapper.current_web_element = "before"
        wrapper, driver = _selenium()
        driver.find_element.return_value.is_displayed.return_value = True
        wrapper.wait_for_element("#a", timeout=1, make_current=False)
        self.assertEqual(web_element_wrapper.current_web_element, "before")

    def test_a_frame_chain_can_start_in_the_current_frame(self):
        with patch("je_web_runner.utils.dom_traversal.shadow_iframe.webdriver_wrapper_instance") as wrapper:
            selenium_switch_iframe_chain(["#inner"], from_top=False)
        wrapper.current_webdriver.switch_to.default_content.assert_not_called()
        wrapper.current_webdriver.switch_to.frame.assert_called_once()


class TestPlaywrightOptions(unittest.TestCase):

    def test_cookie_files(self):
        wrapper, context, _page = _playwright()
        context.cookies.return_value = _JAR
        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder) / "cookies.json")
            self.assertEqual(wrapper.save_cookies(path), path)
            self.assertEqual(read_cookie_file(path), [selenium_cookie(item) for item in _JAR])
            self.assertEqual(wrapper.load_cookies(path), 3)
            self.assertEqual(wrapper.load_cookies(path, current_page_only=True), 1)
            context.add_cookies.assert_called_with([{"name": "sid", "value": "1", "domain": "a.test", "path": "/"}])

    def test_waiting_for_a_title(self):
        wrapper, _context, page = _playwright()
        wrapper.wait_for_title("Cart", 500)
        self.assertEqual(page.wait_for_function.call_args.kwargs, {"arg": "Cart", "timeout": 500})

    def test_recorded_lookups(self):
        wrapper, _context, page = _playwright()
        page.query_selector.return_value = None
        page.query_selector_all.return_value = ["first", "second"]
        with patch.dict(test_object_record.test_object_record_dict, clear=True):
            save_locator("go", "#go")
            wrapper.element_wrapper.current_element = "before"
            with self.assertRaises(WebRunnerException):
                wrapper.find_element_with_test_object_record("go", must_exist=True)
            wrapper.find_elements_with_test_object_record("go", make_current=False)
            self.assertEqual(wrapper.element_wrapper.current_element, "before")
            self.assertEqual(wrapper.element_wrapper.current_element_list, ["first", "second"])
            wrapper.find_elements_with_test_object_record("go")
            self.assertEqual(wrapper.element_wrapper.current_element, "first")
            self.assertIsNone(wrapper.find_element_with_test_object_record("go"))

    def test_choosing_an_option(self):
        wrapper = PlaywrightElementWrapper()
        element = wrapper.current_element = MagicMock()
        element.evaluate.return_value = [0, 2]
        for arguments, sent in (({"value": "a"}, {}), ({"index": 1}, {"index": 1}), ({"label": "A"}, {"label": "A"}),
                                ({"index": 1, "keep_selected": True}, {"index": [0, 2, 1]}),
                                ({"label": "A", "keep_selected": True}, {"index": [0, 2], "label": "A"})):
            with self.subTest(arguments=arguments):
                wrapper.select_option(**arguments)
                element.select_option.assert_called_with(arguments.get("value"), **sent)
        element.evaluate.return_value = []
        wrapper.select_option(value="a", keep_selected=True)
        element.select_option.assert_called_with("a")

    def test_an_attribute_as_selenium_reads_it(self):
        wrapper = PlaywrightElementWrapper()
        element = wrapper.current_element = MagicMock()
        element.evaluate.return_value = "https://a.test/x"
        self.assertEqual(wrapper.get_attribute("href", or_property=True), "https://a.test/x")
        self.assertEqual(element.evaluate.call_args.args[1], "href")
        element.get_attribute.assert_not_called()


if __name__ == "__main__":
    unittest.main()
