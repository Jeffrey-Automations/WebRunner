"""Translating the Playwright commands that are more than a table rule read backwards into Selenium's."""
import unittest

from selenium.webdriver.common.keys import Keys

from je_web_runner.utils.linter.action_linter import lint_action
from je_web_runner.utils.sel_to_pw import BackendTranslationError, translate_for_backend
from je_web_runner.utils.sel_to_pw.backend_inverse import PLAYWRIGHT_TO_SELENIUM, selenium_locator
from je_web_runner.utils.sel_to_pw.backend_types import Untranslatable

_ARGUMENT_RULES = {"unknown_command", "unknown_argument", "missing_argument", "too_many_arguments"}
# At least one action per builder and what it becomes.
CASES = [
    (["WR_pw_launch"], [["WR_set_driver", {"webdriver_name": "chrome", "options": ["--headless=new"]}]]),
    (["WR_pw_launch", {"channel": "msedge", "headless": False, "args": ["--lang=en"]}],
     [["WR_set_driver", {"webdriver_name": "edge", "options": ["--lang=en"]}]]),
    (["WR_pw_new_browser", ["firefox"]],
     [["WR_new_driver", {"webdriver_name": "firefox", "options": ["-headless"]}]]),
    (["WR_pw_new_browser", ["firefox", False]], [["WR_new_driver", {"webdriver_name": "firefox"}]]),
    (["WR_pw_connect_over_cdp", ["http://127.0.0.1:9222/"]],
     [["WR_attach_to_existing_browser", {"debugger_address": "127.0.0.1:9222"}]]),
    (["WR_pw_wait_for_selector", {"selector": "#go"}],
     [["WR_wait_for_element", {"selector": "#go", "timeout": 30, "state": "visible", "make_current": False}]]),
    (["WR_pw_wait_for_selector", {"selector": "//a", "timeout": 500, "state": "hidden"}],
     [["WR_wait_for_element", {"selector": "//a", "by": "xpath", "timeout": 0.5, "state": "hidden"}]]),
    (["WR_pw_wait_for_url", ["**/home**", 2000]], [["WR_wait_for_url", {"pattern": "/home", "timeout": 2}]]),
    (["WR_pw_wait_for_timeout", [250]], [["WR_sleep", {"seconds": 0.25}]]),
    (["WR_pw_clock_set_time", [86400000]], [["WR_clock_freeze", {"moment": "1970-01-02T00:00:00.000+00:00"}]]),
    (["WR_pw_clock_set_time", ["2026-01-01"]], [["WR_clock_freeze", {"moment": "2026-01-01"}]]),
    (["WR_pw_add_cookies", [[{"name": "a", "value": "1", "domain": "x.test", "expires": 1893456000},
                             {"name": "b", "value": "2", "url": "https://x.test/", "expires": -1}]]],
     [["WR_add_cookie", {"cookie_dict": {"name": "a", "value": "1", "domain": "x.test", "path": "/",
                                         "expiry": 1893456000}, "all_sites": True}],
      ["WR_add_cookie", {"cookie_dict": {"name": "b", "value": "2", "url": "https://x.test/"}, "all_sites": True}]]),
    (["WR_pw_switch_to_frame", ["#a"]], [["WR_iframe_switch_chain", {"selectors": ["#a"], "from_top": False}]]),
    (["WR_pw_switch_to_parent_frame"], [["WR_switch", {"switch_type": "parent_frame"}]]),
    (["WR_pw_element_select_option", {"index": 1, "keep_selected": True}],
     [["WR_element_select_by_index", {"index": 1}]]),
    (["WR_pw_element_select_option", {"label": "Two", "keep_selected": True}],
     [["WR_element_select_by_visible_text", {"text": "Two"}]]),
    (["WR_pw_element_press", ["Enter"]], [["WR_element_input", {"input_value": Keys.RETURN}]]),
    (["WR_pw_element_press", ["Control+a"]], [["WR_element_input", {"input_value": f"{Keys.CONTROL}a"}]]),
    (["WR_pw_keyboard_press", ["ArrowDown"]], [["WR_press_keys", {"keys": ["DOWN"]}]]),
    (["WR_pw_keyboard_press", ["Enter"]], [["WR_press_keys", {"keys": [Keys.RETURN]}]]),
    (["WR_pw_keyboard_press", ["+"]], [["WR_press_keys", {"keys": ["+"]}]]),
    (["WR_pw_keyboard_press", ["Control+Shift+Tab"]], [
        ["WR_press_key", {"keycode_on_key_class": Keys.CONTROL}],
        ["WR_press_key", {"keycode_on_key_class": Keys.SHIFT}],
        ["WR_send_keys", {"keys_to_send": Keys.TAB}],
        ["WR_release_key", {"keycode_on_key_class": Keys.SHIFT}],
        ["WR_release_key", {"keycode_on_key_class": Keys.CONTROL}], ["WR_perform"]]),
    (["WR_pw_keyboard_type", ["a\n中"]], [["WR_press_keys", {"keys": ["a", Keys.RETURN, "中"]}]]),
]
REFUSED = [
    ["WR_pw_launch", ["webkit"]],
    ["WR_pw_launch", {"browser": "firefox", "channel": "msedge"}],
    ["WR_pw_launch", {"channel": "chrome-beta"}],
    ["WR_pw_launch", {"slow_mo": 100}],
    ["WR_pw_launch", {"headless": "${headless}"}],
    ["WR_pw_connect_over_cdp", ["ws://127.0.0.1:9222/devtools/browser/x"]],
    ["WR_pw_wait_for_selector", ["text=Go"]],
    ["WR_pw_wait_for_selector", {"selector": "#go", "state": "detached"}],
    ["WR_pw_wait_for_selector", {"selector": "#go", "timeout": 0}],  # no limit there, one check here
    ["WR_pw_wait_for_url", ["https://example.test/"]],
    ["WR_pw_wait_for_url", ["**/a*b**"]],
    ["WR_pw_clock_set_time", ["${now}", 1]],
    ["WR_pw_add_cookies", [{"name": "a"}]],
    ["WR_pw_add_cookies", [[{"name": "a", "value": "1", "domain": "x.test", "partitionKey": "y"}]]],
    ["WR_pw_switch_to_frame", ["//iframe"]],
    ["WR_pw_element_select_option", {"label": "Two"}],
    ["WR_pw_element_select_option", {"value": "2", "keep_selected": True}],
    ["WR_pw_element_select_option", {"index": 1, "label": "Two", "keep_selected": True}],
    ["WR_pw_element_press", ["ArrowLeft"]],
    ["WR_pw_keyboard_press", ["Shift+a"]],
    ["WR_pw_keyboard_press", ["KeyA"]],
    ["WR_pw_keyboard_press", ["ControlOrMeta+a"]],
    ["WR_pw_keyboard_type", ["slow", 50]],
    ["WR_pw_keyboard_type", ["${name}"]],  # the keys of the placeholder, not of its value
    ["WR_pw_connect_over_cdp", ["http://user@127.0.0.1:9222"]],
    ["WR_pw_connect_over_cdp", ["http://127.0.0.1"]],
    ["WR_pw_launch", {"args": "--lang=en"}],
    ["WR_pw_find_elements_with_test_object_record", ["rows"]],  # makes the first one current
    ["WR_pw_click", ["#go"]],
]


class TestPlaywrightToSelenium(unittest.TestCase):

    def test_every_builder(self):
        for action, expected in CASES:
            with self.subTest(action=action):
                self.assertEqual(translate_for_backend([action], "selenium"), expected)
                self.assertEqual([item for item in lint_action(expected) if item["rule"] in _ARGUMENT_RULES], [])
        # The script is checked in a browser; here only that the argument goes along.
        (name, (script, argument)), = translate_for_backend([["WR_pw_evaluate", ["n => n + 1;", 2]]], "selenium")
        self.assertEqual((name, argument), ("WR_execute_script", 2))
        self.assertIn("(n => n + 1\n)", script)
        self.assertEqual({action[0] for action, _expected in CASES} | {"WR_pw_evaluate"}, set(PLAYWRIGHT_TO_SELENIUM))

    def test_what_has_no_faithful_form_is_refused_with_a_reason(self):
        for action in REFUSED:
            with self.subTest(action=action):
                with self.assertRaises(BackendTranslationError) as raised:
                    translate_for_backend([action], "selenium")
                self.assertTrue(raised.exception.problems[0].reason)

    def test_selectors(self):
        for selector, by, body in (("#a > b[x=y]", "css selector", "#a > b[x=y]"),
                                   ("css=a:has(b)", "css selector", "a:has(b)"), ("xpath=//a", "xpath", "//a"),
                                   ("(//a)[2]", "xpath", "(//a)[2]"), ("..", "xpath", "..")):
            self.assertEqual(selenium_locator(selector), (by, body))
        for selector in ("'Go'", "role=button", "id=x", "a >> b", "li:has-text('x')", "a:visible", "xpath=//a >> b", 3):
            with self.subTest(selector=selector), self.assertRaises(Untranslatable):
                selenium_locator(selector)


if __name__ == "__main__":
    unittest.main()
