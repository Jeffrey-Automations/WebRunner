"""
TestObject ↔ Playwright selector 對映工具。
Convert WebRunner ``TestObject`` records into Playwright selector strings.

允許既有以 TestObject 撰寫的腳本直接重用於 Playwright backend。
Lets scripts written against the WebRunner TestObject model run on the
Playwright backend without rewriting locators.
"""
from __future__ import annotations

import re
from typing import Callable

from je_web_runner.utils.exception.exceptions import WebRunnerException
from je_web_runner.utils.test_object.test_object_class import TestObject, normalise_strategy
from je_web_runner.utils.test_object.test_object_record.test_object_record_class import (
    test_object_record,
)


class PlaywrightLocatorError(WebRunnerException):
    """Raised when a TestObject cannot be turned into a valid selector."""


# An id that is a CSS identifier as it stands; ``form:name`` or ``a.b`` after a ``#`` means something else.
_PLAIN_ID = re.compile(r"[A-Za-z_][\w-]*", re.ASCII)


def _attribute(name: str, value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'[{name}="{escaped}"]'


def _xpath_text(value: str) -> str:
    """``value`` as an XPath string; XPath has no escapes, so a text with both quotes is put together."""
    if '"' not in value:
        return f'"{value}"'
    if "'" not in value:
        return f"'{value}'"
    parts = ", '\"', ".join(f'"{part}"' for part in value.split('"'))
    return f"concat({parts})"


def _visible_link(condition: str) -> str:
    """The links whose text meets ``condition`` and that show: Selenium compares the text a link shows."""
    return f"xpath=//a[{condition}] >> visible=true"


# The selector each locator strategy becomes, from the TestObject's name.
_SELECTORS: dict[str, Callable[[str], str]] = {
    "": str,
    "CSS_SELECTOR": str,
    "XPATH": "xpath={}".format,
    "ID": lambda value: f"#{value}" if _PLAIN_ID.fullmatch(value) else _attribute("id", value),
    "NAME": lambda value: _attribute("name", value),
    "CLASS_NAME": ".{}".format,
    "TAG_NAME": str,
    "LINK_TEXT": lambda value: _visible_link(f"normalize-space(.)={_xpath_text(value)}"),
    "PARTIAL_LINK_TEXT": lambda value: _visible_link(f"contains(normalize-space(.), {_xpath_text(value)})"),
}


def test_object_to_selector(test_object: TestObject) -> str:
    """
    將 ``TestObject`` 轉成 Playwright 可識別的選擇器
    Translate a ``TestObject`` into a Playwright-flavoured selector.

    :param test_object: WebRunner TestObject 實例
    :return: Playwright selector 字串
    """
    if test_object is None:
        raise PlaywrightLocatorError("test_object is None")
    name = test_object.test_object_name
    strategy = normalise_strategy(test_object.test_object_type or "")
    to_selector = _SELECTORS.get(strategy)
    if to_selector is not None:
        return to_selector(name)
    raise PlaywrightLocatorError(f"unsupported locator strategy for Playwright: {strategy!r}")


def selector_for_recorded_name(element_name: str) -> str:
    """
    從 ``test_object_record`` 取出已儲存的 TestObject 並轉成 Playwright selector
    Look up a stored TestObject by name and return its Playwright selector.

    :param element_name: 之前以 ``WR_SaveTestObject`` 註冊的名稱
    :return: Playwright selector 字串
    """
    test_object = test_object_record.test_object_record_dict.get(element_name)
    if test_object is None:
        raise PlaywrightLocatorError(f"no test object recorded under name {element_name!r}")
    return test_object_to_selector(test_object)


def raw_selector(selector: str, by: str = "css selector") -> str:
    """
    The Playwright selector for a raw ``selector`` of the strategy ``by``, spelt as Selenium spells it
    (``"css selector"``, ``"xpath"``, ``"id"``, ``"CSS_SELECTOR"`` ...).

    :raises LocatorFileError: when ``by`` is not a locator strategy.
    """
    from je_web_runner.utils.test_object.locator_file import strategy_name
    return test_object_to_selector(TestObject(selector, strategy_name(by)))
