"""
Selenium 命令對應 Playwright 命令的翻譯表
The translation table between the Selenium commands (``WR_*``) and the Playwright ones (``WR_pw_*``).

It follows the "Equivalent commands" table of ``docs/source/Eng/doc/backends/backends_doc.rst``;
``test/unit_test/test_sel_to_pw_backend_doc.py`` fails when a Selenium command of that table is neither
in :data:`SELENIUM_TO_PLAYWRIGHT` nor in :data:`CANNOT_TRANSLATE`.

Two kinds of entry:

* a :class:`Rule`: one command becomes one command. Arguments keep their name unless ``rename`` says
  otherwise, ``convert`` changes a value (seconds to milliseconds …), ``add`` gives the target constant
  arguments and ``defaults`` fills what the source left out when the two commands default differently.
  A rule is read backwards for the other direction unless ``inverse`` is false.
* a builder function: it gets the action's arguments by the Selenium parameter names and returns the
  Playwright actions (one Selenium action may need several), or raises :class:`Untranslatable`.

Argument names and defaults are not repeated here: they are read from the signatures of the registered
commands, so positional arguments are mapped by the source command's parameter order.

A builder has no reverse. The Playwright commands whose Selenium form is not simply a :class:`Rule` read
backwards are in :mod:`~je_web_runner.utils.sel_to_pw.backend_inverse`, the keyboard and pointer rows in
:mod:`~je_web_runner.utils.sel_to_pw.backend_input` and the refusals in
:mod:`~je_web_runner.utils.sel_to_pw.backend_refusals`.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Callable, Mapping

from je_web_runner.utils.device_emulation.presets import DeviceEmulationError, playwright_kwargs
from je_web_runner.utils.driver_dispatch.selenium_script import as_async_function, as_function
from je_web_runner.utils.sel_to_pw.backend_input import INPUT_RULES, QUEUED_INPUT
from je_web_runner.utils.sel_to_pw.backend_refusals import CANNOT_TRANSLATE
from je_web_runner.utils.sel_to_pw.backend_types import (
    NEGATED,
    TIMEOUT,
    Action,
    Builder,
    Conversion,
    Rule,
    Untranslatable,
    flag,
    items,
)
from je_web_runner.utils.sel_to_pw.backend_types import text as _text
from je_web_runner.utils.test_object.locator_file import LocatorFileError, strategy_name
from je_web_runner.utils.test_object.test_object_class import TestObject
from je_web_runner.utils.time_freezer.freezer import TimeFreezerError, to_epoch_ms
from je_web_runner.webdriver.cookie_fields import devtools_cookie
from je_web_runner.webdriver.playwright_locator import test_object_to_selector

__all__ = [
    "Action", "Builder", "CANNOT_TRANSLATE", "Conversion", "QUEUED_COMMANDS", "Rule", "SELENIUM_TO_PLAYWRIGHT",
    "SEQUENCE_COMMANDS", "Untranslatable", "playwright_selector",
]


# ----- value conversions -------------------------------------------------------------------------

def _fields(allowed: Mapping[str, str], other_backend: str) -> Callable[[Any], dict[str, Any]]:
    """A converter for a ``check_dict``: keeps the fields both backends have, renamed by ``allowed``."""
    def convert(check_dict: Any) -> dict[str, Any]:
        if not isinstance(check_dict, dict):
            raise Untranslatable(f"check_dict must be an object, got {check_dict!r}")
        unknown = sorted(key for key in check_dict if key not in allowed)
        if unknown:
            raise Untranslatable(
                f"{other_backend} cannot check {', '.join(unknown)}; both backends check: "
                f"{', '.join(sorted(set(allowed.values())))}")
        return {allowed[key]: value for key, value in check_dict.items()}
    return convert


_PAGE_FIELDS = Conversion(
    _fields({"title": "title", "current_url": "current_url"}, "Playwright"),
    _fields({"title": "title", "current_url": "current_url", "url": "current_url"}, "Selenium"))
_ELEMENT_FIELDS = Conversion(
    _fields({"tag_name": "tag_name", "text": "text"}, "Playwright"),
    _fields({"tag_name": "tag_name", "text": "text"}, "Selenium"))

# Selenium 預設的定位方式 / Selenium's default locator strategy
_CSS_SELECTOR = "css selector"
_GLOB_CHARACTERS = "*{}[]\\"


def _mock_pattern_to_playwright(pattern: Any) -> str:
    """Selenium mocks an exact URL, ``*/path`` or ``**/path``; in a Playwright glob only ``**`` crosses ``/``."""
    if isinstance(pattern, dict):
        raise Untranslatable("a URL pattern given as a dict of URL parts has no Playwright glob")
    text = _text(pattern, "url_pattern")
    return "**/" + text[2:] if text.startswith("*/") else text


def _mock_pattern_to_selenium(pattern: Any) -> str:
    text = _text(pattern, "url_pattern")
    path = text[3:] if text.startswith("**/") else text
    if any(character in path for character in _GLOB_CHARACTERS):
        raise Untranslatable(f"Selenium mocks an exact URL or '**/path', not the glob {text!r}")
    return text


_MOCK_PATTERN = Conversion(_mock_pattern_to_playwright, _mock_pattern_to_selenium)


def _mock_response(response: Any) -> Any:
    if isinstance(response, dict) and "reason" in response:
        raise Untranslatable("Playwright's mock has no 'reason' (the HTTP reason phrase)")
    return response


_MOCK_RESPONSE = Conversion(_mock_response, lambda response: response)


def playwright_selector(selector: Any, by: Any = _CSS_SELECTOR) -> str:
    """The Playwright selector for a Selenium ``(by, selector)`` pair, as the ``TestObject`` translation gives it."""
    try:
        return test_object_to_selector(TestObject(_text(selector, "selector"), strategy_name(by)))
    except LocatorFileError as error:
        raise Untranslatable(str(error)) from error


def _known_strategy(by: Any) -> Any:
    """``by`` as given (both lookups take the same spellings), once a Playwright selector exists for it."""
    playwright_selector("x", by)
    return by


_STRATEGY = Conversion(_known_strategy, _known_strategy)


# ----- builders: one Selenium action that needs more than a rename ---------------------------------

_BROWSERS: dict[str, dict[str, Any]] = {
    "chrome": {"browser": "chromium"},
    "chromium": {"browser": "chromium"},
    "edge": {"browser": "chromium", "channel": "msedge"},
    "firefox": {"browser": "firefox"},
}
_HEADLESS_OPTIONS = ("--headless", "-headless")


# Arguments about Selenium's driver binary and its BiDi channel: Playwright has no driver to download and
# captures console and network events without a switch, so leaving them out changes nothing.
_DRIVER_ONLY = ("install_driver", "webdriver_manager_option_dict", "enable_bidi")
_BROWSER_ARGUMENTS = ("webdriver_name", "options", "kwargs", *_DRIVER_ONLY)


def _start(command: str) -> Builder:
    """
    Start a browser. ``WR_new_driver`` adds one (``WR_pw_new_browser`` does too, also for the first);
    ``WR_set_driver`` makes a new browser the wrapper's only one, as ``WR_pw_launch`` does.
    """
    def build(args: dict[str, Any]) -> list[Action]:
        given = {**args, **(args.get("kwargs") or {})}
        extra = sorted(key for key, value in given.items() if key not in _BROWSER_ARGUMENTS and value)
        if extra:
            raise Untranslatable(f"Selenium driver arguments {extra} have no Playwright equivalent")
        name = given.get("webdriver_name")
        launch = _BROWSERS.get(name.lower() if isinstance(name, str) else "")
        if launch is None:
            raise Untranslatable(
                f"Playwright runs {', '.join(sorted(_BROWSERS))}, not {name!r} (its WebKit is not Safari)")
        options = items(given.get("options"), "options")
        flags = [option for option in options if not str(option).startswith(_HEADLESS_OPTIONS)]
        # Selenium opens a window unless told otherwise; Playwright is headless unless told otherwise.
        arguments = {**launch, "headless": len(flags) != len(options)}
        if flags:
            arguments["args"] = flags
        return [[command, arguments]]
    return build


def _attach(args: dict[str, Any]) -> list[Action]:
    """``WR_attach_to_existing_browser`` takes ``host:port``; Playwright takes the DevTools URL."""
    extra = sorted(key for key in ("options", "experimental_options", "kwargs") if args.get(key))
    if extra:
        raise Untranslatable(f"{', '.join(extra)} cannot be given to a browser Playwright attaches to")
    if str(args.get("webdriver_name", "chrome")).lower() not in ("chrome", "chromium", "edge"):
        raise Untranslatable("Playwright attaches over the DevTools protocol, to Chromium browsers only")
    address = _text(args.get("debugger_address"), "debugger_address")
    # Chrome's DevTools endpoint speaks plain HTTP only.
    endpoint = address if "://" in address else f"http://{address}"  # NOSONAR python:S5332
    return [["WR_pw_connect_over_cdp", {"endpoint_url": endpoint}]]


_WAIT_STATES = {"present": "attached", "visible": "visible", "hidden": "hidden"}


def _wait_for_element(args: dict[str, Any]) -> list[Action]:
    """
    ``WR_wait_for_element`` -> ``WR_pw_wait_for_selector``. Selenium's wait makes the element the current
    one unless told otherwise (and never for ``hidden``), Playwright's only with ``make_current``.
    """
    state = args.get("state", "visible")
    if state == "clickable":
        raise Untranslatable(
            "Playwright's wait has no 'clickable' state (visible and enabled); wait for 'visible': "
            "Playwright waits for an enabled element before it clicks")
    if not isinstance(state, str) or state not in _WAIT_STATES:
        raise Untranslatable(f"unknown wait state {state!r}")
    arguments = {
        "selector": playwright_selector(args.get("selector"), args.get("by", _CSS_SELECTOR)),
        "timeout": TIMEOUT.forward(args.get("timeout", 10.0)),
        "state": _WAIT_STATES[state],
    }
    if flag(args, "make_current", True) and state != "hidden":
        arguments["make_current"] = True
    return [["WR_pw_wait_for_selector", arguments]]


def _assert_title(args: dict[str, Any]) -> list[Action]:
    """``WR_assert_title`` -> the ``title`` field of ``WR_pw_check_current_page``; both name the title found."""
    return [["WR_pw_check_current_page", {"check_dict": {"title": args.get("value")}}]]


def _reload(args: dict[str, Any]) -> list[Action]:
    """``WR_reload``: a refresh, or the DevTools reload Selenium's wrapper sends to skip the cache."""
    if flag(args, "ignore_cache", False):
        return [["WR_pw_cdp", {"method": "Page.reload", "params": {"ignoreCache": True}}]]
    return [["WR_pw_refresh"]]


def _clear_origin_storage(args: dict[str, Any]) -> list[Action]:
    """The same DevTools command Selenium's wrapper sends, through the Playwright page's CDP session."""
    params = {"origin": args.get("origin"), "storageTypes": "all"}
    return [["WR_pw_cdp", {"method": "Storage.clearDataForOrigin", "params": params}]]


def _wait_for_url(args: dict[str, Any]) -> list[Action]:
    """Selenium waits for a URL that contains the pattern; Playwright for one that matches a glob."""
    pattern = _text(args.get("pattern"), "pattern")
    if any(character in pattern for character in _GLOB_CHARACTERS):
        raise Untranslatable(
            f"Selenium waits for a URL that contains {pattern!r}; its characters are wildcards in a Playwright glob")
    return [["WR_pw_wait_for_url", {"url": f"**{pattern}**", "timeout": TIMEOUT.forward(args.get("timeout", 10.0))}]]


def _script(wrap: Callable[[str], str]) -> Builder:
    """Selenium runs a function body with ``arguments``; Playwright calls a function with one argument."""
    def build(args: dict[str, Any]) -> list[Action]:
        expression = wrap(_text(args.get("script"), "script"))
        return [["WR_pw_evaluate", {"expression": expression, "arg": list(args.get("args") or ())}]]
    return build


_COOKIE_FIELDS = frozenset({"name", "value", "domain", "path", "secure", "httpOnly", "sameSite", "expiry"})


def _add_cookie(args: dict[str, Any]) -> list[Action]:
    cookie = args.get("cookie_dict")
    if not isinstance(cookie, dict):
        raise Untranslatable(f"cookie_dict must be an object, got {cookie!r}")
    # Only a cookie for any site may say where it belongs with ``url`` instead of ``domain``.
    by_url = flag(args, "all_sites", False) and bool(cookie.get("url"))
    unknown = sorted(key for key in cookie if key not in _COOKIE_FIELDS and not (key == "url" and by_url))
    if unknown:
        raise Untranslatable(f"cookie field(s) {', '.join(unknown)} have no Playwright equivalent")
    if not cookie.get("domain") and not by_url:
        raise Untranslatable(
            "Selenium adds a cookie without 'domain' to the current page's domain; Playwright needs the domain")
    return [["WR_pw_add_cookies", {"cookies": [devtools_cookie(cookie)]}]]


def _frame_selector(name: Any) -> str:
    if not isinstance(name, str) or not name or '"' in name or "\\" in name:
        raise Untranslatable(
            f"only a frame's id or name can be translated to a selector, not {name!r}; use WR_iframe_switch_chain")
    return ", ".join(f'{tag}[{attribute}="{name}"]' for attribute in ("id", "name") for tag in ("iframe", "frame"))


def _switch(args: dict[str, Any]) -> list[Action]:
    kind = str(args.get("switch_type")).lower()
    if kind == "default_content":
        return [["WR_pw_switch_to_main_frame"]]
    if kind == "parent_frame":
        return [["WR_pw_switch_to_parent_frame"]]
    if kind == "frame":
        return [["WR_pw_switch_to_frame", {"selectors": _frame_selector(args.get("switch_target_name"))}]]
    if kind == "window":
        raise Untranslatable(
            "a window handle is Selenium's own id; Playwright switches pages by index, URL or title "
            "(WR_switch_to_window_by_url and WR_switch_to_window_by_title translate)")
    raise Untranslatable(f"switch type {kind!r} returns a Selenium object and has no Playwright command")


def _iframe_chain(args: dict[str, Any]) -> list[Action]:
    """Selenium's chain starts at the top document unless told otherwise; Playwright's in the current frame."""
    into: Action = ["WR_pw_switch_to_frame", {"selectors": items(args.get("selectors"), "selectors")}]
    return [["WR_pw_switch_to_main_frame"], into] if flag(args, "from_top", True) else [into]


def _emulate_device(args: dict[str, Any]) -> list[Action]:
    """A WebRunner device preset as Playwright context options (Playwright's own device names differ)."""
    try:
        return [["WR_pw_set_context_options", playwright_kwargs(_text(args.get("name"), "name"))]]
    except DeviceEmulationError as error:
        raise Untranslatable(str(error)) from error


def _clock_freeze(args: dict[str, Any]) -> list[Action]:
    """
    ``WR_clock_freeze`` -> ``WR_pw_clock_set_time`` (Playwright's fixed time: ``Date`` stops, timers run).

    The moment is given as ISO text, which ``WR_pw_clock_set_time`` takes as well as milliseconds and
    which reads the same to a person.
    """
    if args.get("advance_ms_per_real_second"):
        raise Untranslatable("Playwright's fixed time does not advance; advance_ms_per_real_second has no equivalent")
    try:
        moment = datetime.fromtimestamp(to_epoch_ms(args.get("moment", "")) / 1000, tz=timezone.utc)
    except (TimeFreezerError, TypeError, ValueError, OverflowError, OSError) as error:
        raise Untranslatable(f"moment must be a literal time to be converted: {error}") from error
    return [["WR_pw_clock_set_time", {"time_ms": moment.isoformat(timespec="milliseconds")}]]


def _network_conditions(args: dict[str, Any]) -> list[Action]:
    """The same DevTools command Selenium's wrapper sends, through the Playwright page's CDP session."""
    params = {
        "offline": args.get("offline", False),
        "latency": args.get("latency", 0),
        "downloadThroughput": args.get("download_throughput", -1),
        "uploadThroughput": args.get("upload_throughput", -1),
    }
    return [["WR_pw_cdp", {"method": "Network.emulateNetworkConditions", "params": params}]]


# ----- the table ---------------------------------------------------------------------------------

def _same(*names: str) -> dict[str, Rule]:
    """``WR_<name>`` -> ``WR_pw_<name>`` with the same arguments."""
    return {f"WR_{name}": Rule(f"WR_pw_{name}") for name in names}


def _cookies(target: str, **rename: str) -> Rule:
    """
    Selenium's cookie commands act on the current page's cookies unless ``all_sites`` is set, Playwright's
    on the whole context unless ``current_page_only`` is.
    """
    return Rule(target, rename={"all_sites": "current_page_only", **rename}, convert={"all_sites": NEGATED},
                defaults={"current_page_only": True}, inverse_defaults={"all_sites": True})


def _select(**rename: str) -> Rule:
    """
    Selenium adds to what a ``<select multiple>`` has selected; Playwright replaces it unless told to keep
    it. Its ``value`` also matches an option's label, so the reverse is in ``backend_inverse``.
    """
    return Rule("WR_pw_element_select_option", rename=rename, add={"keep_selected": True}, inverse=False)


SELENIUM_TO_PLAYWRIGHT: dict[str, Rule | Builder] = {
    # start / stop, several browsers, attach
    "WR_new_driver": _start("WR_pw_new_browser"),
    "WR_set_driver": _start("WR_pw_launch"),
    "WR_quit_all": Rule("WR_pw_quit"),
    "WR_quit_current": Rule("WR_pw_close_browser"),
    "WR_change_index_of_webdriver": Rule("WR_pw_switch_browser", rename={"index_of_webdriver": "index"}),
    "WR_attach_to_existing_browser": _attach,
    # navigation, page info
    **_same("to_url", "back", "forward", "refresh"),
    "WR_reload": _reload,
    "WR_get_current_url": Rule("WR_pw_url"),
    "WR_get_title": Rule("WR_pw_title"),
    "WR_get_page_source": Rule("WR_pw_content"),
    # finding
    # Selenium fails when nothing matches, and a list of matches leaves the current element alone.
    "WR_find_recorded_element": Rule("WR_pw_find_element_with_test_object_record", add={"must_exist": True},
                                     inverse_needs_add=False),
    "WR_find_recorded_elements": Rule("WR_pw_find_elements_with_test_object_record", add={"make_current": False}),
    "WR_find_element_by": Rule("WR_pw_find_element_by", convert={"by": _STRATEGY}),
    "WR_find_elements_by": Rule("WR_pw_find_elements_by", convert={"by": _STRATEGY}),
    # the current element
    **_same("element_click", "element_check", "element_uncheck", "element_hover", "element_inner_text",
            "element_inner_html", "element_submit", "element_value_of_css_property", "element_clear",
            "element_get_property", "element_is_enabled", "element_screenshot"),
    "WR_element_is_selected": Rule("WR_pw_element_is_checked"),
    "WR_element_is_displayed": Rule("WR_pw_element_is_visible"),
    # send_keys and type_text go after the text a field has; fill would replace it.
    "WR_element_input": Rule("WR_pw_element_type_text"),
    "WR_element_get_dom_attribute": Rule("WR_pw_element_get_attribute"),
    "WR_element_get_attribute": Rule("WR_pw_element_get_attribute", add={"or_property": True}),
    "WR_element_change_web_element": Rule("WR_pw_element_change"),
    "WR_element_assert": Rule("WR_pw_element_assert", convert={"check_dict": _ELEMENT_FIELDS}),
    "WR_element_select_by_value": _select(),
    "WR_element_select_by_index": _select(),
    "WR_element_select_by_visible_text": _select(text="label"),
    # devices, permissions, clock
    "WR_emulate_device": _emulate_device,
    **_same("grant_permissions", "clear_permissions"),
    "WR_clock_freeze": _clock_freeze,
    # waits and timeouts
    "WR_wait_for_element": _wait_for_element,
    "WR_wait_for_url": _wait_for_url,
    "WR_wait_for_title": Rule("WR_pw_wait_for_title", convert={"timeout": TIMEOUT}, defaults={"timeout": 10000},
                              inverse_defaults={"timeout": 30}),
    "WR_wait_for_ready_state": Rule("WR_pw_wait_for_load_state", convert={"timeout": TIMEOUT},
                                    add={"state": "load"}, defaults={"timeout": 30000}),
    "WR_set_page_load_timeout": Rule("WR_pw_set_default_navigation_timeout",
                                     rename={"time_to_wait": "timeout_ms"}, convert={"time_to_wait": TIMEOUT}),
    # JavaScript
    "WR_execute_script": _script(as_function),
    "WR_execute_async_script": _script(as_async_function),
    # screenshots, PDF
    "WR_save_screenshot": Rule("WR_pw_screenshot", rename={"file_path": "path"}),
    "WR_save_full_page_screenshot": Rule("WR_pw_screenshot", rename={"file_path": "path"},
                                         add={"full_page": True}),
    "WR_get_screenshot_as_png": Rule("WR_pw_screenshot_bytes"),
    "WR_get_screenshot_as_base64": Rule("WR_pw_screenshot_base64"),
    "WR_print_page": Rule("WR_pw_print_page"),
    # cookies
    "WR_get_cookies": _cookies("WR_pw_get_cookies"),
    "WR_get_cookie": _cookies("WR_pw_get_cookie"),
    "WR_add_cookie": _add_cookie,
    "WR_delete_cookie": _cookies("WR_pw_delete_cookie"),
    "WR_delete_all_cookies": _cookies("WR_pw_clear_cookies"),
    "WR_save_cookies": _cookies("WR_pw_save_cookies", file_path="path"),
    "WR_load_cookies": _cookies("WR_pw_load_cookies", file_path="path"),
    # assertions
    "WR_check_current_webdriver": Rule("WR_pw_check_current_page", convert={"check_dict": _PAGE_FIELDS}),
    "WR_assert_title": _assert_title,
    # tabs
    "WR_new_window": Rule("WR_pw_new_page"),
    "WR_switch": _switch,
    "WR_switch_to_window_by_url": Rule("WR_pw_switch_to_page_by_url"),
    "WR_switch_to_window_by_title": Rule("WR_pw_switch_to_page_by_title"),
    "WR_close_window": Rule("WR_pw_close_page"),
    "WR_bring_to_front": Rule("WR_pw_bring_to_front"),
    # keyboard, pointer, scrolling (the ActionChains commands are in backend_input)
    **INPUT_RULES,
    **_same("scroll_to_top", "scroll_to_bottom"),
    # init script, blocked URLs
    "WR_add_script_to_evaluate_on_new_document": Rule("WR_pw_add_init_script"),
    **_same("block_urls", "unblock_urls"),
    # frames
    "WR_iframe_switch_chain": _iframe_chain,
    "WR_iframe_back_to_default": Rule("WR_pw_switch_to_main_frame"),
    # emulation and context settings
    "WR_set_device_metrics": Rule("WR_pw_set_viewport_size"),
    # The nearest Playwright has to a window size; a viewport is not turned back into a window.
    "WR_set_window_size": Rule("WR_pw_set_viewport_size", inverse=False),
    **_same("set_user_agent", "set_timezone", "set_locale", "set_cache_disabled"),
    # Selenium's command replaces the headers set before unless told to merge, Playwright's the reverse.
    "WR_set_extra_http_headers": Rule("WR_pw_set_extra_http_headers", rename={"merge": "replace"},
                                      convert={"merge": NEGATED}, defaults={"replace": True},
                                      inverse_defaults={"merge": True}),
    "WR_set_geolocation": Rule("WR_pw_set_geolocation", defaults={"accuracy": 100},
                               inverse_defaults={"accuracy": 0}),
    "WR_clear_geolocation_override": Rule("WR_pw_clear_geolocation"),
    "WR_clear_origin_storage": _clear_origin_storage,
    # visual regression, recorder
    **_same("visual_capture_baseline", "visual_compare", "recorder_start", "recorder_stop",
            "recorder_pull_events", "recorder_save"),
    # console, responses
    **_same("event_capture_start", "event_capture_stop", "event_capture_clear", "console_messages",
            "network_responses", "assert_no_console_errors", "assert_no_5xx", "assert_no_4xx_or_5xx"),
    # response mocks
    "WR_route_mock": Rule("WR_pw_route_mock", convert={"url_pattern": _MOCK_PATTERN, "response": _MOCK_RESPONSE}),
    "WR_route_mock_json": Rule("WR_pw_route_mock_json", convert={"url_pattern": _MOCK_PATTERN}),
    "WR_route_unmock": Rule("WR_pw_route_unmock", convert={"url_pattern": _MOCK_PATTERN}),
    "WR_route_clear": Rule("WR_pw_route_clear"),
    # throttling, raw CDP
    **_same("throttle", "throttle_clear", "cdp"),
    "WR_set_network_conditions": _network_conditions,
    "WR_execute_cdp_cmd": Rule("WR_pw_cdp", rename={"cmd": "method", "cmd_args": "params"}, inverse=False),
    # the same helper on both backends
    **_same("local_storage_set", "local_storage_get", "local_storage_remove", "local_storage_clear",
            "local_storage_all", "session_storage_set", "session_storage_get", "session_storage_clear",
            "indexed_db_drop", "sw_unregister", "sw_clear_caches", "sw_bypass", "shadow_query", "upload_file",
            "find_with_healing", "a11y_run_audit", "perf_collect"),
}

# ActionChains commands of the table: Selenium runs them at the next ``WR_perform``, so the translator
# places their translation there.
QUEUED_COMMANDS = QUEUED_INPUT
# The commands whose translation depends on the actions around them; the translator handles them itself.
PERFORM = "WR_perform"
RESET_ACTIONS = "WR_reset_actions"
CLOSES_ONE_BROWSER = frozenset({"WR_quit_current", "WR_pw_close_browser"})
SWITCHES_BROWSER = frozenset({"WR_change_index_of_webdriver", "WR_pw_switch_browser"})
HAR_START, HAR_STOP = "WR_start_har_recording", "WR_stop_har_recording"
PW_HAR_START, PW_HAR_STOP = "WR_pw_start_har_recording", "WR_pw_stop_har_recording"
SEQUENCE_COMMANDS = {
    PERFORM: "runs the ActionChains commands queued before it; the translated ones are placed here",
    RESET_ACTIONS: "forgets the ActionChains commands queued before it; so does the translation",
    HAR_START: f"{PW_HAR_START}, with the path the following {HAR_STOP} gives",
    HAR_STOP: PW_HAR_STOP,
}
