"""
Playwright 元素操作包裝器，對齊 ``WebElementWrapper`` 的常用 API。
Element-operation wrapper for the Playwright backend, mirroring the public
surface of ``WebElementWrapper`` so existing element-flow scripts have an
analogue.

採用「找完元素先存起來、後續動作對著當前元素操作」的流程，與既有
Selenium 路徑一致；亦支援多元素清單與索引切換。
Follows the same "find-then-operate" flow as the Selenium path: actions run
against the currently captured element, and a list-of-elements form supports
index switching.
"""
from __future__ import annotations

from typing import Any

from je_web_runner.utils.driver_dispatch.selenium_script import selenium_get_attribute
from je_web_runner.utils.exception.exceptions import WebRunnerException
from je_web_runner.webdriver._playwright_mixins._common import check_fields
from je_web_runner.utils.logging.loggin_instance import web_runner_logger
from je_web_runner.utils.test_record.test_record_class import record_action_to_list


class PlaywrightElementError(WebRunnerException):
    """Raised when an element-level Playwright operation cannot proceed."""


def _record(name: str, params, error: Exception | None) -> None:
    record_action_to_list(f"Playwright element {name}", params, error)


_SUBMIT_SCRIPT = (
    "el => { const form = el.tagName === 'FORM' ? el : el.form;"
    " if (!form) { throw new Error('element is not in a form'); }"
    " if (form.requestSubmit) { form.requestSubmit(); } else { form.submit(); } }"
)
_CSS_VALUE_SCRIPT = "(el, name) => getComputedStyle(el).getPropertyValue(name)"
# Puts the caret after the field's text. True: done. False: a single-line input whose type has no text
# selection (number, email ...), where the End key does it. None: not a field with a value.
_CARET_TO_END_JS = (
    "el => { if (typeof el.value !== 'string' || typeof el.setSelectionRange !== 'function') return null; "
    "try { el.setSelectionRange(el.value.length, el.value.length); return true; } "
    "catch (error) { return false; } }"
)


# The options selected so far, where a new choice does not replace the old one by itself.
_SELECTED_INDEXES_JS = "el => el.multiple ? Array.from(el.selectedOptions, option => option.index) : []"


class PlaywrightElementWrapper:  # pylint: disable=too-many-public-methods  # one method per command
    """
    Playwright 元素操作包裝器
    Element-operation wrapper for Playwright handles.
    """

    def __init__(self) -> None:
        # A Playwright ElementHandle; Any because Playwright is an optional dependency.
        self.current_element: Any = None
        self.current_element_list: list[object] | None = None

    def _require_element(self):
        if self.current_element is None:
            raise PlaywrightElementError("no current element; call find_element first")
        return self.current_element

    def click(self) -> None:
        """Click the current element; a failure is recorded, not raised."""
        web_runner_logger.info("PlaywrightElementWrapper click")
        try:
            self._require_element().click()
            _record("click", None, None)
        except Exception as error:  # pylint: disable=broad-exception-caught  # recorded; the executor decides
            web_runner_logger.error(f"PlaywrightElementWrapper click failed: {error!r}")
            _record("click", None, error)

    def dblclick(self) -> None:
        """Double-click the current element; a failure is recorded, not raised."""
        web_runner_logger.info("PlaywrightElementWrapper dblclick")
        try:
            self._require_element().dblclick()
            _record("dblclick", None, None)
        except Exception as error:  # pylint: disable=broad-exception-caught  # recorded; the executor decides
            web_runner_logger.error(f"PlaywrightElementWrapper dblclick failed: {error!r}")
            _record("dblclick", None, error)

    def hover(self) -> None:
        """Move the mouse over the current element; a failure is recorded, not raised."""
        web_runner_logger.info("PlaywrightElementWrapper hover")
        try:
            self._require_element().hover()
            _record("hover", None, None)
        except Exception as error:  # pylint: disable=broad-exception-caught  # recorded; the executor decides
            web_runner_logger.error(f"PlaywrightElementWrapper hover failed: {error!r}")
            _record("hover", None, error)

    def fill(self, input_value: str) -> None:
        """Fill (replace) the element's value."""
        web_runner_logger.info(f"PlaywrightElementWrapper fill: {input_value!r}")
        params = {"input_value": input_value}
        try:
            self._require_element().fill(input_value)
            _record("fill", params, None)
        except Exception as error:  # pylint: disable=broad-exception-caught  # recorded; the executor decides
            web_runner_logger.error(f"PlaywrightElementWrapper fill failed: {error!r}")
            _record("fill", params, error)

    def type_text(self, input_value: str, delay: float = 0) -> None:
        """
        Type text key-by-key after the text the field already has, like Selenium ``send_keys``. Playwright
        alone types at the caret, which is at the start of a field that was never focused.
        """
        web_runner_logger.info(f"PlaywrightElementWrapper type_text: {input_value!r}")
        params = {"input_value": input_value, "delay": delay}
        try:
            element = self._require_element()
            # Focus first: focusing an input afterwards would put the caret back at the start.
            element.focus()
            if element.evaluate(_CARET_TO_END_JS) is False:
                element.press("End")
            element.type(input_value, delay=delay)
            _record("type_text", params, None)
        except Exception as error:  # pylint: disable=broad-exception-caught  # recorded; the executor decides
            web_runner_logger.error(f"PlaywrightElementWrapper type_text failed: {error!r}")
            _record("type_text", params, error)

    def press(self, key: str) -> None:
        """Press ``key`` (``Enter``, ``Control+A`` …) on the current element; a failure is recorded, not raised."""
        web_runner_logger.info(f"PlaywrightElementWrapper press: {key!r}")
        params = {"key": key}
        try:
            self._require_element().press(key)
            _record("press", params, None)
        except Exception as error:  # pylint: disable=broad-exception-caught  # recorded; the executor decides
            web_runner_logger.error(f"PlaywrightElementWrapper press failed: {error!r}")
            _record("press", params, error)

    def clear(self) -> None:
        """Clear the value (Playwright equivalent of fill('')) ."""
        self.fill("")

    def check(self) -> None:
        """Tick the current checkbox or radio button; a failure is recorded, not raised."""
        web_runner_logger.info("PlaywrightElementWrapper check")
        try:
            self._require_element().check()
            _record("check", None, None)
        except Exception as error:  # pylint: disable=broad-exception-caught  # recorded; the executor decides
            web_runner_logger.error(f"PlaywrightElementWrapper check failed: {error!r}")
            _record("check", None, error)

    def uncheck(self) -> None:
        """Untick the current checkbox; a failure is recorded, not raised."""
        web_runner_logger.info("PlaywrightElementWrapper uncheck")
        try:
            self._require_element().uncheck()
            _record("uncheck", None, None)
        except Exception as error:  # pylint: disable=broad-exception-caught  # recorded; the executor decides
            web_runner_logger.error(f"PlaywrightElementWrapper uncheck failed: {error!r}")
            _record("uncheck", None, error)

    def select_option(self, value: str | list | None = None, index: int | list | None = None,
                      label: str | list | None = None, keep_selected: bool = False) -> list[str]:
        """
        Select an option of the current ``<select>`` by ``value`` (which a label matches too), ``index`` or
        ``label``; returns the selected values (``[]`` after a failure). In a ``<select multiple>`` the
        options selected before are dropped, unless ``keep_selected`` is true, as on Selenium.
        """
        params = {"value": value, "index": index, "label": label, "keep_selected": keep_selected}
        web_runner_logger.info(f"PlaywrightElementWrapper select_option: {params!r}")
        try:
            element = self._require_element()
            if value is None and index is None and label is None:
                raise PlaywrightElementError("select_option needs a value, an index or a label")
            by = {key: given for key, given in (("index", index), ("label", label)) if given is not None}
            kept = element.evaluate(_SELECTED_INDEXES_JS) if keep_selected else []
            if kept:
                chosen = index if isinstance(index, list) else [index]
                by["index"] = kept if index is None else [*kept, *chosen]
            result = element.select_option(value, **by)
            _record("select_option", params, None)
            return result
        except Exception as error:  # pylint: disable=broad-exception-caught  # recorded; the executor decides
            web_runner_logger.error(f"PlaywrightElementWrapper select_option failed: {error!r}")
            _record("select_option", params, error)
            return []

    def submit(self) -> None:
        """
        送出目前元素所在的表單（元素本身是表單時送出它）
        Submit the current element's form, or the element itself when it is a form,
        through ``requestSubmit`` so the form's submit event and validation run.
        """
        web_runner_logger.info("PlaywrightElementWrapper submit")
        try:
            self._require_element().evaluate(_SUBMIT_SCRIPT)
            _record("submit", None, None)
        except Exception as error:  # pylint: disable=broad-exception-caught  # recorded; the executor decides
            web_runner_logger.error(f"PlaywrightElementWrapper submit failed: {error!r}")
            _record("submit", None, error)

    def value_of_css_property(self, property_name: str) -> str | None:
        """The computed value of CSS ``property_name`` on the current element."""
        params = {"property_name": property_name}
        try:
            value = self._require_element().evaluate(_CSS_VALUE_SCRIPT, property_name)
            _record("value_of_css_property", params, None)
            return value
        except Exception as error:  # pylint: disable=broad-exception-caught  # recorded; the executor decides
            web_runner_logger.error(f"PlaywrightElementWrapper value_of_css_property failed: {error!r}")
            _record("value_of_css_property", params, error)
            return None

    def check_current_element(self, check_dict: dict) -> None:
        """
        斷言目前元素的欄位；不符時拋出例外
        Assert fields of the current element: ``tag_name``, ``text``, ``value``,
        ``visible``, ``enabled``, ``checked``, ``size``, ``location``. Unlike the other
        methods here it raises ``WebRunnerAssertException``, so a failed check fails its
        action. The Playwright twin of ``WR_element_assert``.
        """
        element = self._require_element()
        box = element.bounding_box
        getters = {
            "tag_name": lambda: element.evaluate("el => el.tagName.toLowerCase()"),
            "text": element.inner_text,
            "value": lambda: element.evaluate("el => el.value"),
            "visible": element.is_visible,
            "enabled": element.is_enabled,
            "checked": element.is_checked,
            "size": lambda: {key: (box() or {}).get(key) for key in ("width", "height")},
            "location": lambda: {key: (box() or {}).get(key) for key in ("x", "y")},
        }
        try:
            check_fields(getters, check_dict, "element")
        except Exception as error:
            _record("check_current_element", {"check_dict": check_dict}, error)
            raise
        _record("check_current_element", {"check_dict": check_dict}, None)

    def get_attribute(self, name: str, or_property: bool = False) -> str | None:
        """
        The current element's attribute ``name``; None when it has none or after a recorded failure. With
        ``or_property`` the answer is that of Selenium's ``get_attribute``: the element's property where
        it has one (the text typed into a field, an absolute ``href``, ``"true"`` for a set flag).
        """
        web_runner_logger.info(f"PlaywrightElementWrapper get_attribute: {name!r}")
        params = {"name": name, "or_property": or_property}
        try:
            element = self._require_element()
            value = element.evaluate(selenium_get_attribute(), name) if or_property else element.get_attribute(name)
            _record("get_attribute", params, None)
            return value
        except Exception as error:  # pylint: disable=broad-exception-caught  # recorded; the executor decides
            web_runner_logger.error(f"PlaywrightElementWrapper get_attribute failed: {error!r}")
            _record("get_attribute", params, error)
            return None

    def get_property(self, name: str):
        """Read a JS property via the element handle."""
        web_runner_logger.info(f"PlaywrightElementWrapper get_property: {name!r}")
        params = {"name": name}
        try:
            handle = self._require_element().get_property(name)
            value = handle.json_value() if handle is not None else None
            _record("get_property", params, None)
            return value
        except Exception as error:  # pylint: disable=broad-exception-caught  # recorded; the executor decides
            web_runner_logger.error(f"PlaywrightElementWrapper get_property failed: {error!r}")
            _record("get_property", params, error)
            return None

    def inner_text(self) -> str | None:
        """The current element's rendered text, or None after a recorded failure."""
        web_runner_logger.info("PlaywrightElementWrapper inner_text")
        try:
            value = self._require_element().inner_text()
            _record("inner_text", None, None)
            return value
        except Exception as error:  # pylint: disable=broad-exception-caught  # recorded; the executor decides
            web_runner_logger.error(f"PlaywrightElementWrapper inner_text failed: {error!r}")
            _record("inner_text", None, error)
            return None

    def inner_html(self) -> str | None:
        """The current element's inner HTML, or None after a recorded failure."""
        web_runner_logger.info("PlaywrightElementWrapper inner_html")
        try:
            value = self._require_element().inner_html()
            _record("inner_html", None, None)
            return value
        except Exception as error:  # pylint: disable=broad-exception-caught  # recorded; the executor decides
            web_runner_logger.error(f"PlaywrightElementWrapper inner_html failed: {error!r}")
            _record("inner_html", None, error)
            return None

    def is_visible(self) -> bool:
        """Whether the current element is visible; False after a recorded failure."""
        web_runner_logger.info("PlaywrightElementWrapper is_visible")
        try:
            value = self._require_element().is_visible()
            _record("is_visible", None, None)
            return value
        except Exception as error:  # pylint: disable=broad-exception-caught  # recorded; the executor decides
            web_runner_logger.error(f"PlaywrightElementWrapper is_visible failed: {error!r}")
            _record("is_visible", None, error)
            return False

    def is_enabled(self) -> bool:
        """Whether the current element is enabled; False after a recorded failure."""
        web_runner_logger.info("PlaywrightElementWrapper is_enabled")
        try:
            value = self._require_element().is_enabled()
            _record("is_enabled", None, None)
            return value
        except Exception as error:  # pylint: disable=broad-exception-caught  # recorded; the executor decides
            web_runner_logger.error(f"PlaywrightElementWrapper is_enabled failed: {error!r}")
            _record("is_enabled", None, error)
            return False

    def is_checked(self) -> bool:
        """Whether the current checkbox or radio button is ticked; False after a recorded failure."""
        web_runner_logger.info("PlaywrightElementWrapper is_checked")
        try:
            value = self._require_element().is_checked()
            _record("is_checked", None, None)
            return value
        except Exception as error:  # pylint: disable=broad-exception-caught  # recorded; the executor decides
            web_runner_logger.error(f"PlaywrightElementWrapper is_checked failed: {error!r}")
            _record("is_checked", None, error)
            return False

    def scroll_into_view(self) -> None:
        """Scroll the current element into view if it is not; a failure is recorded, not raised."""
        web_runner_logger.info("PlaywrightElementWrapper scroll_into_view")
        try:
            self._require_element().scroll_into_view_if_needed()
            _record("scroll_into_view", None, None)
        except Exception as error:  # pylint: disable=broad-exception-caught  # recorded; the executor decides
            web_runner_logger.error(f"PlaywrightElementWrapper scroll_into_view failed: {error!r}")
            _record("scroll_into_view", None, error)

    def screenshot(self, filename: str) -> str | None:
        """Save a screenshot of the current element as ``filename`` + ``.png``; returns the path, None on failure."""
        web_runner_logger.info(f"PlaywrightElementWrapper screenshot: {filename}")
        params = {"filename": filename}
        try:
            target = filename + ".png"
            self._require_element().screenshot(path=target)
            _record("screenshot", params, None)
            return target
        except Exception as error:  # pylint: disable=broad-exception-caught  # recorded; the executor decides
            web_runner_logger.error(f"PlaywrightElementWrapper screenshot failed: {error!r}")
            _record("screenshot", params, error)
            return None

    def change_element(self, element_index: int) -> None:
        """Switch ``current_element`` to ``current_element_list[element_index]``."""
        web_runner_logger.info(f"PlaywrightElementWrapper change_element: {element_index}")
        params = {"element_index": element_index}
        try:
            elements = self.current_element_list
            if not elements:
                raise PlaywrightElementError("no element list captured")
            self.current_element = elements[element_index]  # pylint: disable=unsubscriptable-object  # checked above
            _record("change_element", params, None)
        except Exception as error:  # pylint: disable=broad-exception-caught  # recorded; the executor decides
            web_runner_logger.error(f"PlaywrightElementWrapper change_element failed: {error!r}")
            _record("change_element", params, error)


# 全域單例，呼叫 PlaywrightWrapper.find_element_with_test_object_record 時會更新此實例
# Global singleton; PlaywrightWrapper.find_element_with_test_object_record updates it.
playwright_element_wrapper = PlaywrightElementWrapper()
