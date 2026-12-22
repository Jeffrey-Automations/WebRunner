"""Every step of a run is in the test record, including the ones that never touch the browser."""
import json
from unittest.mock import MagicMock, PropertyMock

import pytest

from je_web_runner.utils.executor.action_executor import executor
from je_web_runner.utils.generate_report.interactive_html_report import generate_interactive_html
from je_web_runner.utils.test_record.test_record_class import test_record_instance as record_store
from je_web_runner.webdriver.webdriver_wrapper import webdriver_wrapper_instance as wrapper


@pytest.fixture(autouse=True)
def recording():
    enabled, kept = record_store.init_record, record_store.test_record_list
    record_store.clean_record()
    record_store.init_record = True
    yield
    record_store.init_record, record_store.test_record_list = enabled, kept


def _outcomes():
    return [(record["function_name"], record["program_exception"] == "None")
            for record in record_store.test_record_list]


def test_failures_without_a_wrapper_call_are_recorded():
    executor.execute_action([
        ["WR_set_var", {"name": "a", "value": 1}],
        ["WR_assert_var", {"var": "a", "op": "eq", "value": 2}],
        ["WR_no_such_command"],
    ])
    assert _outcomes() == [("WR_set_var", True), ("WR_assert_var", False), ("WR_no_such_command", False)]


def test_a_failure_inside_a_block_is_recorded_once():
    executor.execute_action([["WR_repeat", {"times": 1, "do": [["WR_fail", {"message": "no"}]]}]])
    assert _outcomes() == [("WR_fail", False)]


def test_a_handled_failure_does_not_count():
    cleanup = [["WR_set_var", {"name": "a", "value": 1}]]
    executor.execute_action([["WR_try", {"do": [["WR_fail"]], "on_error": cleanup}]])
    assert all(passed for _name, passed in _outcomes())


def test_a_retried_action_leaves_one_failure():
    executor.set_retry_policy(retries=2)
    try:
        executor.execute_action([["WR_fail"]])
    finally:
        executor.set_retry_policy(retries=0)
    assert _outcomes() == [("WR_fail", False)]


def test_an_action_a_wrapper_recorded_is_not_recorded_again():
    driver = MagicMock(title="Shop")
    wrapper.current_webdriver, kept = driver, wrapper.current_webdriver
    try:
        executor.execute_action([["WR_get_title"], ["WR_assert_title", {"value": "Other"}]])
    finally:
        wrapper.current_webdriver = kept
    assert _outcomes() == [("webdriver wrapper get_title", True), ("webdriver wrapper get_title", True),
                           ("WR_assert_title", False)]


def test_a_getter_that_fails_is_recorded_once():
    driver = MagicMock()
    type(driver).title = PropertyMock(side_effect=RuntimeError("window closed"))
    wrapper.current_webdriver, kept = driver, wrapper.current_webdriver
    try:
        executor.execute_action([["WR_get_title"]])
    finally:
        wrapper.current_webdriver = kept
    assert _outcomes() == [("webdriver wrapper get_title", False)]


def test_switching_recording_on_is_not_a_step():
    record_store.init_record = False
    executor.execute_action([["WR_set_record_enable", {"set_enable": True}], ["WR_set_var", {"name": "a", "value": 1}]])
    assert _outcomes() == [("WR_set_var", True)]


def test_recorded_arguments_are_masked():
    executor.execute_action([["WR_no_such_command", {"password": "hunter2"}], ["WR_no_such_command", ["a", 1]]])
    assert "hunter2" not in json.dumps(record_store.test_record_list)
    assert record_store.test_record_list[1]["local_param"] == {"args": ["a", 1]}


@pytest.mark.parametrize("target", ["frame", "window", "default_content", "parent_frame"])
def test_switching_does_not_ask_for_an_alert(target):
    driver = MagicMock()
    alert = PropertyMock(side_effect=AssertionError("read the alert"))
    type(driver.switch_to).alert = alert
    wrapper.current_webdriver, kept = driver, wrapper.current_webdriver
    try:
        wrapper.switch(target, "main")
    finally:
        wrapper.current_webdriver = kept
    alert.assert_not_called()
    assert _outcomes() == [("webdriver wrapper switch", True)]


def test_the_picture_of_a_failure_is_not_a_step_and_belongs_to_the_failure(tmp_path):
    driver = MagicMock()
    driver.get_screenshot_as_png.return_value = b"png"
    wrapper.current_webdriver, kept = driver, wrapper.current_webdriver
    executor.set_failure_screenshot_dir(str(tmp_path))
    try:
        executor.execute_action([["WR_fail", {"message": "no"}]])
    finally:
        executor.set_failure_screenshot_dir(None)
        wrapper.current_webdriver = kept
    assert _outcomes() == [("WR_fail", False)]
    page = generate_interactive_html(screenshot_dir=str(tmp_path))
    failed_step = page[page.index("<details class='step-fail'"):]
    assert "<img class='shot'" in failed_step[:failed_step.index("</details>")]
