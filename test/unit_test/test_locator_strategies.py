"""Every documented spelling of a locator strategy must reach Selenium as the value Selenium takes."""
import unittest
from unittest.mock import MagicMock, patch

from selenium.webdriver.common.by import By

from je_web_runner.utils.linter.action_linter import lint_action
from je_web_runner.utils.project.template.template_keyword import template_keyword_1, template_keyword_2
from je_web_runner.utils.self_healing.healing_locator import _by_for
from je_web_runner.utils.test_object.locator_file import save_locator
from je_web_runner.utils.test_object.test_object_class import TestObject, get_test_object_type_list
from je_web_runner.utils.test_object.test_object_record.test_object_record_class import test_object_record
from je_web_runner.webdriver.playwright_locator import test_object_to_selector as to_selector
from je_web_runner.webdriver.webdriver_wrapper import WebDriverWrapper


def _spellings():
    """``(spelling, Selenium value)`` for every strategy, written as its name and as its value."""
    for name in get_test_object_type_list():
        value = getattr(By, name)
        yield from ((name, value), (name.lower(), value), (value, value))


class TestLocatorStrategies(unittest.TestCase):

    def setUp(self):
        self.wrapper = WebDriverWrapper()
        self.wrapper.current_webdriver = MagicMock()
        records = patch.dict(test_object_record.test_object_record_dict, clear=True)
        records.start()
        self.addCleanup(records.stop)

    def test_find_element_passes_the_selenium_value(self):
        for spelling, value in _spellings():
            with self.subTest(spelling=spelling):
                self.wrapper.find_element(TestObject("x", spelling))
                self.wrapper.current_webdriver.find_element.assert_called_with(value, "x")
                self.wrapper.find_elements(TestObject("x", spelling))
                self.wrapper.current_webdriver.find_elements.assert_called_with(value, "x")

    def test_locator_file_entries_reach_selenium(self):
        save_locator("submit", "#go")
        self.wrapper.find_element_with_test_object_record("submit")
        self.wrapper.current_webdriver.find_element.assert_called_with("css selector", "#go")

    def test_recorded_mouse_action_passes_the_selenium_value(self):
        save_locator("menu", "nav", "TAG_NAME")
        self.wrapper._action_chain = MagicMock()
        self.wrapper.move_to_element_with_test_object("menu")
        self.wrapper.current_webdriver.find_element.assert_called_with("tag name", "nav")

    def test_playwright_and_healing_take_the_selenium_spelling(self):
        self.assertEqual(to_selector(TestObject("#go", "css selector")), "#go")
        self.assertEqual(to_selector(TestObject("Buy", "link text")), to_selector(TestObject("Buy", "LINK_TEXT")))
        self.assertEqual(_by_for("css selector"), "css selector")

    def test_the_spelling_given_is_kept(self):
        self.assertEqual(TestObject("x", "css selector").test_object_type, "css selector")

    def test_unknown_strategy_is_refused(self):
        with self.assertRaises(TypeError):
            TestObject("x", "colour")


class TestProjectTemplates(unittest.TestCase):

    def test_sample_keyword_files_use_registered_commands_only(self):
        """The samples once loaded the package ``time``, which the executor refuses by default."""
        for actions in (template_keyword_1, template_keyword_2):
            rules = {finding["rule"] for finding in lint_action(actions)}
            self.assertFalse(rules & {"unknown_command", "unknown_argument", "missing_argument", "legacy_name"}, rules)
            self.assertNotIn("WR_add_package_to_executor", [action[0] for action in actions])


if __name__ == "__main__":
    unittest.main()
