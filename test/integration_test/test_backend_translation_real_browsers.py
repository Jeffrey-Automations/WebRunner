"""
An action file means the same in the browser it was written for and, translated, in the other one.

Each script runs in a real headless Chrome through Selenium and in a real headless Chromium through
Playwright. It skips when Playwright, its Chromium or Chrome is not available (CI installs neither).
"""
import unittest
from http.server import BaseHTTPRequestHandler
from unittest.mock import patch

import pytest

pytest.importorskip("playwright.sync_api", reason="Playwright is optional")

from je_web_runner.utils.sel_to_pw.backend_translate import translate_for_backend  # noqa: E402
from je_web_runner.utils.test_object.test_object_record.test_object_record_class import test_object_record  # noqa: E402

from ._both_backends import BothBackends, run  # noqa: E402

_PAGE = """<!DOCTYPE html><title>Shop</title>
<p id=words>Go shopping</p><a id=folded href=/x style="display:none">Go</a><a id=long href=/long>Go now</a>
<a id=exact href=/exact><b>Go</b></a><a id=quoted href=/q>Say "it's"</a>
<input id="form:name" value=start><input id=a.b value=dot><input id=tick type=checkbox checked>
<select id=many multiple><option value=1>One<option value=2>Two<option value=3>Three</select>
<select id=one><option value=1>One<option value=2>Two</select>
<form id=form onsubmit="document.title = 'sent ' + this.q.value; return false"><input id=q name=q></form>"""
_FRAMES = {
    "/frames": "<title>top</title><iframe id=outer src=/outer></iframe>",
    "/outer": "<p id=where>outer</p><iframe id=inner src=/inner></iframe>",
    "/inner": "<p id=where>inner</p>",
}
_SLOW_TITLE = "<title>loading</title><script>setTimeout(() => { document.title = 'All done'; }, 400);</script>"


class _Site(BaseHTTPRequestHandler):
    """Answers every path with the page above, a frame, or a title that changes under a strict policy."""

    def do_GET(self):  # noqa: N802  # the name http.server calls
        """Serve the page."""
        html = _SLOW_TITLE if self.path == "/slow" else _FRAMES.get(self.path, _PAGE)
        body = html.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        if self.path == "/slow":  # no eval: a wait must not need it
            self.send_header("Content-Security-Policy", "script-src 'unsafe-inline'")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):  # noqa: A002  # pylint: disable=redefined-builtin  # http.server's name
        """Keep the test output quiet."""


def _found(name, succeeds):
    """Whether the action ``succeeds`` succeeds, kept in the variable ``name``."""
    return ["WR_if", {"condition": {"succeeds": succeeds}, "then": [["WR_set_var", {"name": name, "value": "yes"}]],
                      "otherwise": [["WR_set_var", {"name": name, "value": "no"}]]}]


class _Browsers(BothBackends):
    handler = _Site

    def setUp(self):
        records = patch.dict(test_object_record.test_object_record_dict, clear=True)
        records.start()
        self.addCleanup(records.stop)

    def _same(self, *actions, written_for="selenium", path="/"):
        """The results of ``actions`` on the page ``path``, which must be equal on both backends."""
        open_page = ["WR_to_url" if written_for == "selenium" else "WR_pw_to_url", {"url": f"{self.first}{path}"}]
        selenium, playwright = self.on_both([open_page, *actions], written_for)
        self.assertEqual(selenium[-1], playwright[-1])
        return selenium[-1]


class TestSeleniumFiles(_Browsers):
    """Files of ``WR_*`` commands."""

    def test_every_strategy_finds_the_element_selenium_finds(self):
        cases = [("link text", "Go", "exact"), ("partial link text", "Go", "long"),
                 ("partial link text", "it's", "quoted"), ("link text", 'Say "it\'s"', "quoted"),
                 ("id", "form:name", "form:name"), ("id", "a.b", "a.b"),
                 ("id", "one", "one"), ("name", "q", "q"), ("tag name", "form", "form"),
                 ("xpath", "//select[2]", "one"), ("css selector", "a[href='/long']", "long")]
        for by, selector, expected in cases:
            with self.subTest(by=by, selector=selector):
                self.assertEqual(self._same(["WR_find_element_by", [selector, by]],
                                            ["WR_element_get_dom_attribute", ["id"]]), expected)
                self.assertEqual(self._same(
                    ["WR_save_locator", {"name": "it", "value": selector, "by": by}],
                    ["WR_find_recorded_element", ["it"]], ["WR_element_get_dom_attribute", ["id"]]), expected)

    def test_a_recorded_lookup_without_a_match_fails(self):
        script = [["WR_save_locator", {"name": "none", "value": "#none"}],
                  _found("hit", ["WR_find_recorded_element", ["none"]]), ["WR_note", ["${hit}"]]]
        self.assertEqual(self._same(*script), "no")

    def test_finding_a_list_keeps_the_current_element(self):
        self.assertEqual(self._same(
            ["WR_save_locator", {"name": "links", "value": "a"}], ["WR_find_element_by", ["#one"]],
            ["WR_find_recorded_elements", ["links"]], ["WR_element_get_dom_attribute", ["id"]]), "one")

    def test_get_attribute_answers_with_the_property(self):
        cases = [("#exact", "href", f"{self.first}/exact"), ("#tick", "checked", "true"), ("#q", "checked", None),
                 ("#words", "id", "words"), ("#words", "missing", None)]
        for selector, name, expected in cases:
            with self.subTest(selector=selector, name=name):
                self.assertEqual(self._same(["WR_find_element_by", [selector]],
                                            ["WR_element_get_attribute", [name]]), expected)
        self.assertEqual(self._same(["WR_find_element_by", ["form:name", "id"]], ["WR_element_input", ["ed"]],
                                    ["WR_element_get_attribute", ["value"]]), "started")

    def test_choices_in_a_multiple_select_add_up(self):
        chosen = ["WR_execute_script",
                  ["return Array.from(document.querySelector('#many').selectedOptions, o => o.value)"]]
        self.assertEqual(self._same(
            ["WR_find_element_by", ["#many"]], ["WR_element_select_by_value", ["3"]],
            ["WR_element_select_by_index", [0]], ["WR_element_select_by_visible_text", ["Two"]], chosen),
            ["1", "2", "3"])
        for choice in (["WR_element_select_by_index", [1]], ["WR_element_select_by_visible_text", ["Two"]]):
            self.assertEqual(self._same(["WR_find_element_by", ["#one"]], choice,
                                        ["WR_element_get_property", ["value"]]), "2")

    def test_waiting_for_a_title(self):
        self.assertEqual(self._same(["WR_wait_for_title", ["done", 5]], ["WR_get_title"], path="/slow"), "All done")
        self.assertEqual(self._same(_found("came", ["WR_wait_for_title", ["never", 0.3]]), ["WR_note", ["${came}"]]),
                         "no")


class TestPlaywrightFiles(_Browsers):
    """Files of ``WR_pw_*`` commands."""

    def _pw(self, *actions, path="/"):
        return self._same(*actions, written_for="playwright", path=path)

    def test_evaluate_takes_an_expression_or_a_function(self):
        self.assertEqual(self._pw(["WR_pw_evaluate", ["document.title;"]]), "Shop")
        self.assertEqual(self._pw(["WR_pw_evaluate", ["(names) => names.map(n => n + '!')", ["a", "b"]]]), ["a!", "b!"])
        self.assertEqual(self._pw(["WR_pw_evaluate", ["async () => 7 // later"]]), 7)

    def test_a_wait_leaves_the_current_element_alone(self):
        wait = {"selector": "xpath=//select[1]", "state": "attached"}
        read = ["WR_pw_element_get_attribute", ["id"]]
        self.assertEqual(self._pw(["WR_pw_find_element_by", ["#one"]], ["WR_pw_wait_for_selector", wait], read), "one")
        self.assertEqual(self._pw(["WR_pw_find_element_by", ["#one"]],
                                  ["WR_pw_wait_for_selector", {**wait, "make_current": True}], read), "many")

    def test_frames_are_relative_to_the_current_one(self):
        where = ["WR_pw_evaluate", ["document.querySelector('#where').textContent"]]
        enter = [["WR_pw_wait_for_load_state"], ["WR_pw_switch_to_frame", ["#outer"]],
                 ["WR_pw_switch_to_frame", [["#inner"]]]]
        self.assertEqual(self._pw(*enter, where, path="/frames"), "inner")
        self.assertEqual(self._pw(*enter, ["WR_pw_switch_to_parent_frame"], where, path="/frames"), "outer")

    def test_keys(self):
        focus = [["WR_pw_find_element_by", ["#q"]], ["WR_pw_element_click"]]
        self.assertEqual(self._pw(*focus, ["WR_pw_keyboard_type", ["old+A"]], ["WR_pw_keyboard_press", ["Control+a"]],
                                  ["WR_pw_keyboard_type", ["new"]], ["WR_pw_keyboard_press", ["ArrowLeft"]],
                                  ["WR_pw_keyboard_press", ["Backspace"]], ["WR_pw_keyboard_press", ["Enter"]],
                                  ["WR_pw_title"]), "sent nw")
        self.assertEqual(self._pw(*focus, ["WR_pw_element_type_text", ["typed"]],
                                  ["WR_pw_element_press", ["Control+a"]], ["WR_pw_keyboard_type", ["x"]],
                                  ["WR_pw_element_press", ["Enter"]], ["WR_pw_title"]), "sent x")

    def test_choosing_an_option_and_freezing_the_clock(self):
        self.assertEqual(self._pw(["WR_pw_find_element_by", ["#one"]],
                                  ["WR_pw_element_select_option", {"label": "Two", "keep_selected": True}],
                                  ["WR_pw_element_get_property", ["value"]]), "2")
        self.assertEqual(self._pw(["WR_pw_clock_set_time", [86400000]], ["WR_pw_refresh"],
                                  ["WR_pw_evaluate", ["Date.now()"]]), 86400000)


class TestAWholePlaywrightFile(unittest.TestCase):

    def test_it_starts_and_closes_a_selenium_browser(self):
        script = translate_for_backend([
            ["WR_pw_launch", {"browser": "chromium", "args": ["--lang=en"]}],
            ["WR_pw_to_url", {"url": "data:text/html,<title>Hello</title><a>Go</a>"}],
            ["WR_pw_wait_for_selector", ["a"]], ["WR_pw_title"], ["WR_pw_quit"]], "selenium")
        self.assertEqual(run(script)[3], "Hello")


if __name__ == "__main__":
    unittest.main()
