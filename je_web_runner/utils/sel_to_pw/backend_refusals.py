"""
沒有忠實對應的命令與原因
The commands that have no faithful translation, each with the reason an author reads when a file that
uses one is run on the other backend: :data:`CANNOT_TRANSLATE` for Selenium's on Playwright and
:data:`CANNOT_TRANSLATE_TO_SELENIUM` for Playwright's on Selenium.

A command that is neither here nor in the translation table is refused as well, with a general reason;
these lists are for the commands whose reason helps (what to write instead, or why nothing can).
"""
from __future__ import annotations

RECORDED_NAME = (
    "it acts on a recorded TestObject without making it the current element, and no Playwright command "
    "takes a recorded name that way")
_WINDOW = "Playwright controls the viewport, not the OS window (WR_set_window_size becomes the viewport size)"
_DIALOG = "Selenium answers the dialog that is open; Playwright needs WR_pw_set_dialog_policy before the " \
          "action that opens it"
_APPIUM = "Appium sessions are WebDriver sessions; Playwright has no mobile-app backend"
_HANDLE = "a window handle is Selenium's own id; Playwright counts pages (WR_pw_page_count) and switches " \
          "by index, URL or title"
_TAB_NAMES = "the WR_multi_tab_* commands keep tab names for Selenium window handles; Playwright switches " \
             "pages by index, URL or title"
_FETCH = "it drives Chromium's Fetch domain through Selenium, which would fight Playwright's own request " \
         "interception; mock responses with WR_route_mock, which translates"
_SCREEN = "AutoControl acts on this machine's screen, and the command checks that the Selenium browser's " \
          "window is visible there; it has no such check for a Playwright window"
_NATIVE = "AutoControl sends real mouse and keyboard input to the Selenium browser's window, which it finds " \
          "and checks through the Selenium driver"

CANNOT_TRANSLATE: dict[str, str] = {
    # sessions that are WebDriver's own
    "WR_start_remote_driver": "Selenium Grid speaks the WebDriver protocol, which Playwright does not",
    "WR_appium_start": _APPIUM,
    "WR_appium_quit": _APPIUM,
    "WR_set_webdriver_options_capability": "it sets a capability on Selenium's Options object; Playwright "
                                           "takes its settings as WR_pw_launch arguments",
    "WR_execute": "it sends a raw WebDriver command, a protocol Playwright does not speak",
    "WR_get_log": "it reads Selenium's driver logs; on Playwright console messages come from "
                  "WR_pw_event_capture_start and WR_pw_console_messages",
    "WR_chrome_options_with_extension":
        "it builds Selenium ChromeOptions; on Playwright an extension needs WR_pw_launch_persistent with "
        "extension_paths and a profile directory",
    # the OS window, window handles
    "WR_maximize_window": _WINDOW,
    "WR_minimize_window": _WINDOW,
    "WR_fullscreen_window": _WINDOW,
    "WR_set_window_position": _WINDOW,
    "WR_set_window_rect": _WINDOW,
    "WR_get_window_position": _WINDOW,
    "WR_get_window_rect": _WINDOW,
    "WR_get_window_handles": _HANDLE,
    "WR_get_current_window_handle": _HANDLE,
    "WR_multi_tab_register": _TAB_NAMES,
    "WR_multi_tab_open": _TAB_NAMES,
    "WR_multi_tab_switch": _TAB_NAMES,
    "WR_multi_tab_close": _TAB_NAMES,
    # dialogs
    "WR_alert_accept": _DIALOG,
    "WR_alert_dismiss": _DIALOG,
    "WR_alert_text": "Selenium reads the dialog that is open; Playwright has handled it by then "
                     "(WR_pw_last_dialog reads it afterwards)",
    # devices
    "WR_list_devices": "the device names differ: WebRunner's presets on Selenium, Playwright's descriptors there",
    "WR_clear_device_metrics": "WR_set_device_metrics becomes a Playwright viewport size, which has no "
                               "'clear'; set the size wanted with WR_set_device_metrics",
    # ActionChains on a recorded TestObject, or relative to where the pointer is
    "WR_move_to_element": f"{RECORDED_NAME}; use WR_find_recorded_element and then WR_element_hover",
    "WR_move_to_element_with_offset": RECORDED_NAME,
    "WR_drag_and_drop": "it drags one recorded TestObject onto another by name; WR_pw_drag_and_drop needs "
                        "the two selectors, which are known only when the file runs",
    "WR_drag_and_drop_offset": "it drags a recorded TestObject by name; WR_pw_drag_and_drop_offset needs the "
                               "selector, which is known only when the file runs",
    "WR_send_keys_to_element": f"{RECORDED_NAME}; use WR_find_recorded_element and then WR_element_input",
    "WR_move_by_offset": "it moves the pointer relative to where it is; WR_pw_mouse_move takes page "
                         "coordinates, and the pointer's position is known only when the file runs",
    # waits and timeouts
    "WR_implicitly_wait": "Playwright's element lookup does not wait; wait with WR_wait_for_element, which translates",
    "WR_explicit_wait": "its condition is a Python callable, which an action file cannot hold and Playwright "
                        "cannot run; wait with WR_wait_for_element or WR_wait_for_url, which translate",
    "WR_set_script_timeout": "WR_pw_evaluate has no timeout",
    # the current element
    "WR_element_get_select": "it returns Selenium's Select object; the WR_element_select_by_* commands translate",
    # downloads
    "WR_set_download_directory": "Playwright saves a download with WR_pw_download(selector, save_to), in one step",
    "WR_wait_for_download": "Playwright keeps a download in its own directory until WR_pw_download saves it",
    # what only Selenium's channels offer
    "WR_dom_mutations": "DOM mutation capture exists only on Selenium (BiDi)",
    "WR_bidi_backend_subscribe": "it subscribes to a Selenium BiDi event; on Playwright console messages come "
                                 "from WR_pw_event_capture_start and WR_pw_console_messages",
    "WR_cdp_tap_start": "it records the DevTools commands Selenium's driver is sent; Playwright's calls do "
                        "not pass through that driver",
    "WR_enable_fetch_interception": _FETCH,
    "WR_disable_fetch_interception": _FETCH,
    "WR_fetch_continue_request": _FETCH,
    "WR_fetch_fail_request": _FETCH,
    "WR_fetch_fulfill_request": _FETCH,
    "WR_dismiss_cookie_consent": "it looks for consent buttons through the Selenium driver, and there is no "
                                 "Playwright command that does",
    # real input through AutoControl
    "WR_ac_fill_native_file_dialog": _SCREEN,
    "WR_ac_assert_image_on_screen": _SCREEN,
    "WR_ac_click_element_native": _NATIVE,
    "WR_ac_basic_auth": _NATIVE,
}


def _by_selector(*instead: str) -> str:
    return ("it finds a selector, waits for it and acts on it in one step, without making it the current "
            f"element; use WR_pw_find_element_by and then {' and '.join(instead)}, which translate")


_COORDINATES = "it takes page coordinates; Selenium's pointer commands act on a recorded TestObject or " \
               "relative to where the pointer is"
_POLICY = "Playwright decides about a dialog before it opens; Selenium answers the one that is open, with " \
          "WR_alert_accept, WR_alert_dismiss and WR_alert_text"
_TRACE = "it records for Playwright's trace viewer, and Selenium has no such recording"
_VIDEO = "it records a video through the Playwright context, which Selenium does not do"
_CLOCK = "Playwright's clock also controls timers; Selenium freezes Date and performance.now only " \
         "(WR_pw_clock_set_time translates)"
_DESCRIPTOR = "the device names differ: Playwright's descriptors here, WebRunner's presets on Selenium " \
              "(WR_emulate_device)"

CANNOT_TRANSLATE_TO_SELENIUM: dict[str, str] = {
    # a selector and an action in one command
    "WR_pw_click": _by_selector("WR_pw_element_click"),
    "WR_pw_hover": _by_selector("WR_pw_element_hover"),
    "WR_pw_check": _by_selector("WR_pw_element_check"),
    "WR_pw_uncheck": _by_selector("WR_pw_element_uncheck"),
    "WR_pw_fill": _by_selector("WR_pw_element_clear", "WR_pw_element_type_text"),
    "WR_pw_type_text": _by_selector("WR_pw_element_type_text"),
    "WR_pw_press": _by_selector("WR_pw_element_press"),
    "WR_pw_select_option": _by_selector("WR_pw_element_select_option"),
    "WR_pw_find_element": "it only returns the match, for a selector in Playwright's syntax; use "
                          "WR_pw_find_element_by, which translates",
    "WR_pw_find_elements": "it only returns the matches, for a selector in Playwright's syntax; use "
                           "WR_pw_find_elements_by, which translates",
    "WR_pw_find_by": "Selenium has no lookup by role, label, placeholder or test id; use "
                     "WR_pw_find_element_by, which translates",
    "WR_pw_element_fill": "it sets the value at once, whatever the field takes; use WR_pw_element_clear and "
                          "WR_pw_element_type_text, which translate",
    # dialogs, pointer, clock, devices
    "WR_pw_set_dialog_policy": _POLICY,
    "WR_pw_last_dialog": _POLICY,
    "WR_pw_mouse_click": _COORDINATES,
    "WR_pw_mouse_move": _COORDINATES,
    "WR_pw_clock_install": _CLOCK,
    "WR_pw_clock_run_for": _CLOCK,
    "WR_pw_emulate": _DESCRIPTOR,
    "WR_pw_list_devices": _DESCRIPTOR,
    # recordings, saved state, downloads
    "WR_pw_tracing_start": _TRACE,
    "WR_pw_tracing_save_chunk": _TRACE,
    "WR_pw_tracing_stop": _TRACE,
    "WR_pw_video_start": _VIDEO,
    "WR_pw_video_stop": _VIDEO,
    "WR_pw_save_storage_state": "it saves cookies and localStorage together for a new Playwright context; "
                                "WR_pw_save_cookies translates",
    "WR_pw_download": "Selenium saves downloads into a directory set beforehand (WR_set_download_directory, "
                      "WR_wait_for_download)",
    "WR_pw_set_default_timeout": "Playwright waits before every action and this limits that wait; Selenium's "
                                 "actions do not wait",
}
