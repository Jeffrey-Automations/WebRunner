"""
Playwright 命令翻成 Selenium 命令時，不能只把規則反過來讀的那些
The Playwright commands whose Selenium form is more than a table rule read backwards.

:mod:`~je_web_runner.utils.sel_to_pw.backend_rules` lists one command for one command and is read in both
directions. The builders here cover the other Playwright commands that have a faithful Selenium form:
starting a browser, waiting, running JavaScript, cookies, frames, keys. Each gets the action's arguments
by the Playwright parameter names and returns the Selenium actions, or raises :class:`Untranslatable`.

A Playwright selector is richer than a CSS selector (``text=``, ``role=``, ``>>``, ``:has-text()`` …);
:func:`selenium_locator` takes the CSS and XPath ones and refuses the rest.
"""
from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any
from urllib.parse import urlsplit

from selenium.webdriver.common.keys import Keys

from je_web_runner.utils.sel_to_pw.backend_input import KEYS
from je_web_runner.utils.sel_to_pw.backend_types import (
    SECONDS,
    TIMEOUT,
    Action,
    Builder,
    Untranslatable,
    number,
    text,
)
from je_web_runner.webdriver.cookie_fields import devtools_cookie

# ----- selectors ---------------------------------------------------------------------------------

_CSS, _XPATH_BY = "css selector", "xpath"
_ENGINE = re.compile(r"([\w:*+-]+)=", re.ASCII)  # how Playwright tells ``engine=body`` from CSS
_XPATH = re.compile(r"\(*//|\.\.")
_PLAYWRIGHT_ONLY = re.compile(
    r">>|:(?:has-text|text|text-is|text-matches|visible|nth-match|light|near|above|below|left-of|right-of)\b(?!-)")


def selenium_locator(selector: Any) -> tuple[str, str]:
    """The Selenium ``(by, selector)`` of a Playwright selector that is plain CSS or XPath."""
    given = text(selector, "selector").strip()
    engine = _ENGINE.match(given)
    if engine is not None and engine[1] in ("css", _XPATH_BY):
        by, body = (_XPATH_BY if engine[1] == _XPATH_BY else _CSS), given[engine.end():]
    elif engine is not None or given[:1] in ("'", '"'):
        raise Untranslatable(f"Selenium has no equivalent of the Playwright selector {given!r}; use CSS or XPath")
    else:
        by, body = (_XPATH_BY if _XPATH.match(given) else _CSS), given
    if ">>" in body or (by == _CSS and _PLAYWRIGHT_ONLY.search(body)):
        raise Untranslatable(f"{given!r} uses Playwright's own selector syntax; use plain CSS or XPath")
    return by, body


# ----- starting a browser ------------------------------------------------------------------------

_FIREFOX = "firefox"
_CHROMIUM_CHANNELS = {None: "chrome", "chrome": "chrome", "msedge": "edge"}


def _driver(browser: Any, channel: Any) -> str:
    """The Selenium driver for a Playwright browser and channel; only Chromium has channels."""
    if browser == "chromium" and channel in _CHROMIUM_CHANNELS:
        return _CHROMIUM_CHANNELS[channel]
    if browser == _FIREFOX and channel is None:
        return _FIREFOX
    raise Untranslatable(f"Selenium has no driver for browser={browser!r}, channel={channel!r}")


def _headless_flags(driver: str, headless: Any) -> list[str]:
    if not isinstance(headless, bool):
        raise Untranslatable(f"headless must be a literal true or false to be converted, got {headless!r}")
    if not headless:
        return []
    return ["-headless" if driver == _FIREFOX else "--headless=new"]


def _start(command: str) -> Builder:
    """The reverse of the ``WR_set_driver`` / ``WR_new_driver`` rows."""
    def build(args: dict[str, Any]) -> list[Action]:
        launch = {**(args.get("options") or {}), **(args.get("launch_kwargs") or {})}
        channel, given_flags = launch.pop("channel", None), launch.pop("args", None) or []
        if launch:
            raise Untranslatable(f"Playwright launch options {sorted(launch)} have no Selenium equivalent")
        driver = _driver(args.get("browser", "chromium"), channel)
        flags = [*_headless_flags(driver, args.get("headless", True)), *given_flags]
        return [[command, {"webdriver_name": driver, **({"options": flags} if flags else {})}]]
    return build


def _attach(args: dict[str, Any]) -> list[Action]:
    """The reverse of ``WR_attach_to_existing_browser``, which takes ``host:port``."""
    endpoint = urlsplit(text(args.get("endpoint_url"), "endpoint_url"))
    if endpoint.scheme != "http" or not endpoint.port or endpoint.path.strip("/") or endpoint.username:
        raise Untranslatable("Selenium attaches to a DevTools address of the form http://host:port only")
    return [["WR_attach_to_existing_browser", {"debugger_address": endpoint.netloc}]]


# ----- waits -------------------------------------------------------------------------------------

_DEFAULT_TIMEOUT_MS = 30000
_STATES = {"attached": "present", "visible": "visible", "hidden": "hidden"}


def _seconds(args: dict[str, Any]) -> float:
    timeout = args.get("timeout")
    return TIMEOUT.backward(_DEFAULT_TIMEOUT_MS if timeout is None else timeout)  # type: ignore[misc]


def _wait_for_selector(args: dict[str, Any]) -> list[Action]:
    state = args.get("state", "visible")
    if state not in _STATES:
        raise Untranslatable(f"Selenium has no wait for the state {state!r}; 'hidden' also accepts an absent element")
    by, selector = selenium_locator(args.get("selector"))
    arguments: dict[str, Any] = {"selector": selector, "timeout": _seconds(args), "state": _STATES[state]}
    if by != _CSS:
        arguments["by"] = by
    if state != "hidden" and not args.get("make_current", False):
        arguments["make_current"] = False
    return [["WR_wait_for_element", arguments]]


def _wait_for_url(args: dict[str, Any]) -> list[Action]:
    """Selenium waits for a URL that contains a text, which is what ``**text**`` says."""
    glob = text(args.get("url"), "url")
    part = glob[2:-2] if len(glob) > 4 and glob.startswith("**") and glob.endswith("**") else ""
    if not part or any(character in part for character in "*{}[]\\"):
        raise Untranslatable(f"Selenium waits for a URL that contains a text; write **text** instead of {glob!r}")
    return [["WR_wait_for_url", {"pattern": part, "timeout": _seconds(args)}]]


def _wait_for_timeout(args: dict[str, Any]) -> list[Action]:
    return [["WR_sleep", {"seconds": SECONDS.backward(args.get("timeout_ms"))}]]  # type: ignore[misc]


# ----- JavaScript, clock -------------------------------------------------------------------------

def _evaluate(args: dict[str, Any]) -> list[Action]:
    """Playwright gives the value of an expression, and calls it with the argument when it is a function."""
    expression = text(args.get("expression"), "expression").strip().rstrip(";")
    script = ("return ((value) => typeof value === 'function' ? value(arguments[0]) : value)"
              f"(({expression}\n));")
    return [["WR_execute_script", [script] if args.get("arg") is None else [script, args["arg"]]]]


def _clock_set_time(args: dict[str, Any]) -> list[Action]:
    """The moment as ISO text: ``WR_clock_freeze`` reads a small number as seconds, Playwright as milliseconds."""
    moment = args.get("time_ms")
    if not isinstance(moment, str):
        try:
            stamp = datetime.fromtimestamp(number(moment, "the time") / 1000, tz=timezone.utc)
        except (ValueError, OverflowError, OSError) as error:
            raise Untranslatable(f"{moment!r} is not a time in milliseconds: {error}") from error
        moment = stamp.isoformat(timespec="milliseconds")
    return [["WR_clock_freeze", {"moment": moment}]]


# ----- cookies, frames, options ------------------------------------------------------------------

_COOKIE_FIELDS = frozenset({"name", "value", "url", "domain", "path", "expires", "httpOnly", "secure", "sameSite"})


def _add_cookies(args: dict[str, Any]) -> list[Action]:
    cookies = args.get("cookies")
    if not isinstance(cookies, (list, tuple)) or not all(isinstance(cookie, dict) for cookie in cookies):
        raise Untranslatable(f"cookies must be a list of objects, got {cookies!r}")
    unknown = sorted({key for cookie in cookies for key in cookie if key not in _COOKIE_FIELDS})
    if unknown:
        raise Untranslatable(f"cookie field(s) {', '.join(unknown)} have no Selenium equivalent")
    actions: list[Action] = []
    for cookie in cookies:
        converted = devtools_cookie(cookie)
        if "expires" in converted:
            converted["expiry"] = converted.pop("expires")
        actions.append(["WR_add_cookie", {"cookie_dict": converted, "all_sites": True}])
    return actions


def _switch_to_frame(args: dict[str, Any]) -> list[Action]:
    given = args.get("selectors")
    chain = [selenium_locator(selector) for selector in ([given] if isinstance(given, str) else given or [])]
    if any(by != _CSS for by, _selector in chain):
        raise Untranslatable("WR_iframe_switch_chain takes CSS selectors only")
    return [["WR_iframe_switch_chain", {"selectors": [selector for _by, selector in chain], "from_top": False}]]


def _switch_to_parent_frame(_args: dict[str, Any]) -> list[Action]:
    return [["WR_switch", {"switch_type": "parent_frame"}]]


def _select_option(args: dict[str, Any]) -> list[Action]:
    """An option by its place or its text. A value matches a label as well on Playwright, so it does not go."""
    if not args.get("keep_selected", False):
        raise Untranslatable("Playwright drops what a <select multiple> has selected and Selenium adds to it; "
                             "it translates with keep_selected=true")
    given = {key: args[key] for key in ("value", "index", "label") if args.get(key) is not None}
    if len(given) == 1 and isinstance(given.get("index"), int):
        return [["WR_element_select_by_index", {"index": given["index"]}]]
    if len(given) == 1 and isinstance(given.get("label"), str):
        return [["WR_element_select_by_visible_text", {"text": given["label"]}]]
    raise Untranslatable("Selenium selects one option at a time: give one index or one label "
                         "(Playwright's value matches a label too)")


# ----- keys --------------------------------------------------------------------------------------

_KEY_NAMES: dict[str, str] = {}
for _name, _key in KEYS.items():
    _KEY_NAMES.setdefault(_key, _name)
# WR_press_keys reads "RETURN" as the keypad's Enter, so the main Enter key goes by its character.
_MAIN_ENTER = Keys.RETURN
_HELD = ("Control", "Alt", "Meta")
_CARET_FREE = frozenset({"Enter", "NumpadEnter", "Escape", "Tab", *(f"F{index}" for index in range(1, 13))})


def _split(key: str) -> tuple[list[str], str]:
    """``Control+Shift+K`` as its modifiers and its last key; the plus sign itself may be that key."""
    if key.endswith("+"):
        head, last = key[:-2], "+"
    else:
        head, _plus, last = key.rpartition("+")
    return (head.split("+") if head else []), last


def _character(key: str) -> str:
    """What Selenium sends for one Playwright key: the character, or the code of a special key."""
    if len(key) == 1:
        return key
    if key not in _KEY_NAMES:
        raise Untranslatable(f"Selenium has no key for {key!r}")
    return getattr(Keys, _KEY_NAMES[key])


def _chord(args: dict[str, Any]) -> tuple[list[str], str]:
    """The characters of the held keys, and the last key of ``args["key"]``."""
    modifiers, last = _split(text(args.get("key"), "key"))
    allowed = _HELD if len(last) == 1 else (*_HELD, "Shift")
    unknown = [modifier for modifier in modifiers if modifier not in allowed]
    if unknown:
        raise Untranslatable(f"the keys {'+'.join(unknown)} cannot be held for {last!r} on Selenium"
                             + ("; give the shifted character itself" if "Shift" in unknown else ""))
    return [_character(modifier) for modifier in modifiers], last


def _pressed(key: str) -> str:
    """How ``WR_press_keys`` names one Playwright key."""
    if len(key) == 1:
        return key
    if key == "Enter":
        return _MAIN_ENTER
    if key not in _KEY_NAMES:
        raise Untranslatable(f"Selenium has no key for {key!r}")
    return _KEY_NAMES[key]


def _keyboard_press(args: dict[str, Any]) -> list[Action]:
    held, last = _chord(args)
    if not held:
        return [["WR_press_keys", {"keys": [_pressed(last)]}]]
    return [
        *(["WR_press_key", {"keycode_on_key_class": character}] for character in held),
        ["WR_send_keys", {"keys_to_send": _character(last)}],
        *(["WR_release_key", {"keycode_on_key_class": character}] for character in reversed(held)),
        ["WR_perform"],
    ]


def _element_press(args: dict[str, Any]) -> list[Action]:
    """Selenium moves the caret to the end before it sends keys to an element, so only keys that ignore it go."""
    held, last = _chord(args)
    if last not in _CARET_FREE and not (held and len(last) == 1):
        raise Untranslatable(f"what {last!r} does depends on the caret, which Selenium moves to the end of the text")
    return [["WR_element_input", {"input_value": "".join(held) + _character(last)}]]


_TYPED_KEYS = {"\n": _MAIN_ENTER, "\t": Keys.TAB}


def _keyboard_type(args: dict[str, Any]) -> list[Action]:
    if args.get("delay"):
        raise Untranslatable("Selenium types without a delay between the keys")
    return [["WR_press_keys", {"keys": [_TYPED_KEYS.get(character, character)
                                        for character in text(args.get("text"), "text")]}]]


PLAYWRIGHT_TO_SELENIUM: dict[str, Builder] = {
    "WR_pw_launch": _start("WR_set_driver"),
    "WR_pw_new_browser": _start("WR_new_driver"),
    "WR_pw_connect_over_cdp": _attach,
    "WR_pw_wait_for_selector": _wait_for_selector,
    "WR_pw_wait_for_url": _wait_for_url,
    "WR_pw_wait_for_timeout": _wait_for_timeout,
    "WR_pw_evaluate": _evaluate,
    "WR_pw_clock_set_time": _clock_set_time,
    "WR_pw_add_cookies": _add_cookies,
    "WR_pw_switch_to_frame": _switch_to_frame,
    "WR_pw_switch_to_parent_frame": _switch_to_parent_frame,
    "WR_pw_element_select_option": _select_option,
    "WR_pw_element_press": _element_press,
    "WR_pw_keyboard_press": _keyboard_press,
    "WR_pw_keyboard_type": _keyboard_type,
}
