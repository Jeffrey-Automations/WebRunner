Browser backends
================

WebRunner drives browsers with Selenium, the default, or with Playwright. You choose by the commands you write: Selenium
commands start with ``WR_``, Playwright commands with ``WR_pw_``.

.. contents:: On this page
   :local:
   :depth: 1

Which one to use
----------------

.. list-table::
   :header-rows: 1
   :widths: 50 50

   * - Selenium
     - Playwright
   * - Installed with WebRunner
     - Installed separately
   * - Chrome, Edge, Firefox, Safari, Internet Explorer
     - Chromium, Firefox, WebKit
   * - Selenium Grid, and phones through Appium
     - Traces and video of a run
   * - You wait for elements yourself
     - Waits before every action until the element can be used

Using Playwright
----------------

.. code-block:: bash

    pip install playwright
    python -m playwright install chromium

.. code-block:: json

    [
      ["WR_pw_launch", {"browser": "chromium", "headless": true}],
      ["WR_pw_to_url", {"url": "https://www.selenium.dev/selenium/web/web-form.html"}],
      ["WR_pw_check_current_page", {"check_dict": {"title": "Web form"}}],
      ["WR_pw_fill", {"selector": "#my-text-id", "value": "hello"}],
      ["WR_pw_click", {"selector": "button"}],
      ["WR_pw_find_element_by", {"selector": "#message"}],
      ["WR_pw_element_assert", {"check_dict": {"text": "Received!"}}],
      ["WR_pw_quit"]
    ]

From Python, use ``playwright_wrapper_instance`` and ``playwright_element_wrapper``:

.. code-block:: python

    from je_web_runner import playwright_wrapper_instance as page

    page.launch("chromium", headless=True)
    page.to_url("https://example.com")
    page.screenshot("page.png")
    page.quit()

Running the same file on the other backend
------------------------------------------

.. code-block:: bash

    webrunner -e hello.json --backend playwright

``--backend`` translates every action before the file runs. A command without a faithful equivalent makes WebRunner refuse the
whole file, and the message lists every such command. ``--backend selenium`` translates ``WR_pw_*`` commands the other way.
Commands that use no browser stay as they are. A list or file that another command runs is translated when that command runs,
so a refusal in it comes at that point.

Where the two backends have different defaults, the translation sets the option that keeps the meaning of the file, such as
``current_page_only`` or ``all_sites`` for cookies. A value the translation depends on has to be written out: a time to wait, a
switch such as ``from_top``, or text that is typed key by key (``WR_send_keys``, ``WR_pw_keyboard_type``). A file with a
``${variable}`` in such a place is refused; to type a variable, use ``WR_element_input`` or ``WR_pw_element_type_text``.

Three differences remain:

* The window. A headless Selenium browser and a Playwright page start with different sizes. Set the size in the file when the
  layout matters.
* New tabs. On Selenium, extra headers and the other DevTools settings belong to the tab in which they were set. On Playwright
  they apply to every page of the context.
* Selectors. Playwright's own selectors (``text=``, ``role=``, ``>>``, ``:visible``) have no Selenium form, so a file that uses
  them is refused. CSS and XPath work on both.

Equivalent commands
-------------------

Timeouts are seconds on Selenium and milliseconds on Playwright.

.. list-table::
   :header-rows: 1
   :widths: 16 30 30 24

   * - Task
     - Selenium
     - Playwright
     - Difference
   * - Start / stop
     - ``WR_new_driver``, ``WR_quit_all``
     - ``WR_pw_launch``, ``WR_pw_quit``
     - Playwright runs Chromium, Firefox or WebKit, with one context per
       browser.
   * - Several browsers
     - ``WR_new_driver`` more than once, ``WR_change_index_of_webdriver``,
       ``WR_quit_current``
     - ``WR_pw_new_browser``, ``WR_pw_switch_browser``,
       ``WR_pw_close_browser``, ``WR_pw_browser_count``
     - Each Playwright browser keeps its own pages and settings; one
       Playwright runtime serves them all, and ``WR_pw_quit`` closes every
       one. After one is closed, the indexes of the others stay on Selenium
       and move down on Playwright, so ``--backend`` refuses a later switch.
   * - Attach, profile, remote
     - ``WR_attach_to_existing_browser``, ``WR_chrome_options_with_extension``,
       ``WR_start_remote_driver``
     - ``WR_pw_connect_over_cdp``, ``WR_pw_launch_persistent``
       (``extension_paths``), ``WR_pw_connect`` (a Playwright browser server)
     - An attached or persistent Playwright context keeps its options: the
       settings that rebuild a context raise there. Quitting an attached
       browser only disconnects.
   * - Navigate
     - ``WR_to_url``, ``WR_back``, ``WR_forward``, ``WR_refresh``
     - ``WR_pw_to_url``, ``WR_pw_back``, ``WR_pw_forward``, ``WR_pw_refresh``
     - ``WR_pw_to_url`` accepts ``goto`` options such as ``wait_until``.
   * - Page info
     - ``WR_get_current_url``, ``WR_get_title``, ``WR_get_page_source``
     - ``WR_pw_url``, ``WR_pw_title``, ``WR_pw_content``
     - Names only.
   * - Find a recorded ``TestObject``
     - ``WR_find_recorded_element``, ``WR_find_recorded_elements``
     - ``WR_pw_find_element_with_test_object_record``,
       ``WR_pw_find_elements_with_test_object_record``
     - The ``TestObject`` is translated to a Playwright selector.
   * - Find by a raw selector
     - ``WR_find_element_by`` / ``WR_find_elements_by`` (``by``: ``css
       selector``, ``xpath``, ``id`` …)
     - ``WR_pw_find_element_by`` / ``WR_pw_find_elements_by``;
       ``WR_pw_find_element`` / ``WR_pw_find_elements``
     - The ``_by`` commands are twins: the same ``by`` spellings, the first
       match becomes the current element and nothing matching fails;
       ``_elements_by`` sets the element list only. ``WR_pw_find_element``
       and ``WR_pw_find_elements`` take a Playwright selector and only
       return the match (``None`` when nothing matches).
   * - Check, hover, element text
     - ``WR_element_check``, ``WR_element_uncheck``, ``WR_element_hover``,
       ``WR_element_inner_text``, ``WR_element_inner_html``,
       ``WR_element_is_selected``
     - ``WR_pw_element_check``, ``WR_pw_element_uncheck``,
       ``WR_pw_element_hover``, ``WR_pw_element_inner_text``,
       ``WR_pw_element_inner_html``, ``WR_pw_element_is_checked``
     - ``WR_element_hover`` moves the mouse at once, where
       ``WR_move_to_element`` waits for ``WR_perform``.
   * - JavaScript dialogs
     - ``WR_alert_accept`` (``prompt_text``), ``WR_alert_dismiss``,
       ``WR_alert_text``: answer the dialog that is open
     - ``WR_pw_set_dialog_policy``, ``WR_pw_last_dialog``: decide before the
       dialog opens
     - Playwright dismisses a dialog nobody planned for, so its answer has to
       be set beforehand.
   * - Named devices, permissions, fake clock
     - ``WR_emulate_device`` / ``WR_list_devices``,
       ``WR_grant_permissions`` / ``WR_clear_permissions``,
       ``WR_clock_freeze``
     - ``WR_pw_emulate`` / ``WR_pw_list_devices``,
       ``WR_pw_grant_permissions`` / ``WR_pw_clear_permissions``,
       ``WR_pw_clock_install`` / ``_set_time`` / ``_run_for``
     - Selenium's use Chromium DevTools and WebRunner's own device presets;
       permission names follow Playwright's. ``WR_clock_freeze`` patches
       ``Date`` and ``performance.now``; Playwright's clock also controls
       timers.
   * - Click, hover
     - ``WR_element_click``; ``WR_left_click`` / ``WR_move_to_element``
       then ``WR_perform``
     - ``WR_pw_element_click`` / ``WR_pw_element_hover``, or ``WR_pw_click``
       / ``WR_pw_hover`` with a selector
     - Selenium's ActionChains commands queue until ``WR_perform``;
       Playwright acts at once.
   * - Type
     - ``WR_element_input``
     - ``WR_pw_element_type_text``, ``WR_pw_element_fill``
     - ``WR_element_input`` and ``type_text`` type after the text a field
       already has; ``fill`` replaces the value.
   * - Select an option
     - ``WR_element_select_by_value`` / ``_by_index`` / ``_by_visible_text``
     - ``WR_pw_select_option``, ``WR_pw_element_select_option``
     - Both Playwright commands take a value, or the keywords ``index`` /
       ``label``; ``WR_pw_select_option`` takes a selector first. In a
       ``<select multiple>`` Selenium adds to the choice and Playwright
       replaces it, unless ``keep_selected`` is true.
   * - Wait
     - ``WR_implicitly_wait``, ``WR_wait_for_element`` (``present`` /
       ``visible`` / ``clickable`` / ``hidden``), ``WR_wait_for_url``,
       ``WR_wait_for_title``, ``WR_wait_for_ready_state``
     - ``WR_pw_wait_for_selector`` / ``_url`` / ``_load_state`` /
       ``_timeout``, ``WR_pw_wait_for_title``
     - Playwright also waits for an element to be actionable before every
       action. Selenium's wait timeouts are in seconds. ``WR_wait_for_element``
       makes the element current unless ``make_current`` is false;
       ``WR_pw_wait_for_selector`` does so only when it is true. A timeout of
       0 checks once on Selenium and waits without limit on Playwright.
   * - Timeouts
     - ``WR_set_page_load_timeout``, ``WR_set_script_timeout``
     - ``WR_pw_set_default_timeout``,
       ``WR_pw_set_default_navigation_timeout``
     - Seconds on Selenium, milliseconds on Playwright.
   * - JavaScript
     - ``WR_execute_script``, ``WR_execute_async_script``
     - ``WR_pw_evaluate``
     - ``WR_set_allow_arbitrary_script(False)`` closes both.
   * - Screenshot
     - ``WR_save_screenshot``, ``WR_save_full_page_screenshot``,
       ``WR_get_screenshot_as_png``, ``WR_get_screenshot_as_base64``
     - ``WR_pw_screenshot`` (``full_page``), ``WR_pw_screenshot_bytes``,
       ``WR_pw_screenshot_base64``
     - Same forms on both.
   * - PDF
     - ``WR_print_page``
     - ``WR_pw_print_page``
     - Playwright prints only from headless Chromium.
   * - Cookies
     - ``WR_get_cookies``, ``WR_get_cookie``, ``WR_add_cookie``,
       ``WR_delete_cookie``, ``WR_delete_all_cookies``, ``WR_save_cookies``,
       ``WR_load_cookies``
     - ``WR_pw_get_cookies``, ``WR_pw_get_cookie``, ``WR_pw_add_cookies``
       (a list), ``WR_pw_delete_cookie``, ``WR_pw_clear_cookies``,
       ``WR_pw_save_cookies``, ``WR_pw_load_cookies``,
       ``WR_pw_save_storage_state`` (load it back with the ``storage_state``
       context option)
     - Selenium's commands act on the cookies of the current page, or with
       ``all_sites`` on those of every site (Chromium only). Playwright's act
       on the whole context, or with ``current_page_only`` on the current page.
       Both backends read each other's cookie files. The storage state holds
       cookies and localStorage together.
   * - Submit, CSS value, attributes
     - ``WR_element_submit``, ``WR_element_value_of_css_property``,
       ``WR_element_get_dom_attribute``, ``WR_element_get_attribute``
     - ``WR_pw_element_submit``, ``WR_pw_element_value_of_css_property``,
       ``WR_pw_element_get_attribute``
     - Playwright's ``get_attribute`` reads the DOM attribute. With
       ``or_property`` it answers like ``WR_element_get_attribute``: the
       property first, so the full address of a link or the typed value.
       ``WR_pw_element_submit`` uses the form's ``requestSubmit``, so its
       submit event and validation run.
   * - Assertions
     - ``WR_check_current_webdriver``, ``WR_element_assert``
     - ``WR_pw_check_current_page`` (``title``, ``url`` / ``current_url``,
       ``viewport_size``, ``page_count``), ``WR_pw_element_assert``
       (``tag_name``, ``text``, ``value``, ``visible``, ``enabled``,
       ``checked``, ``size``, ``location``)
     - Both raise, so a mismatch fails its action. The Selenium ones also
       record it in the test record; ``WR_set_raise_wrapper_errors``
       with ``false`` brings back the old behaviour of letting the
       action pass.
   * - Tabs
     - ``WR_new_window``, ``WR_switch``, ``WR_switch_to_window_by_url``,
       ``WR_switch_to_window_by_title``, ``WR_close_window``
     - ``WR_pw_new_page``, ``WR_pw_switch_to_page`` (by index),
       ``WR_pw_switch_to_page_by_url``, ``WR_pw_switch_to_page_by_title``,
       ``WR_pw_close_page``, ``WR_pw_page_count``, ``WR_pw_bring_to_front``
     - URL and title match a case-sensitive substring on both; Playwright also
       tracks pages the site opens itself.
   * - Scroll, drag by an offset
     - ``WR_scroll``, ``WR_scroll_to_top``, ``WR_scroll_to_bottom``,
       ``WR_drag_and_drop_offset``
     - ``WR_pw_scroll``, ``WR_pw_scroll_to_top``, ``WR_pw_scroll_to_bottom``,
       ``WR_pw_drag_and_drop_offset``
     - Playwright's drag takes a selector; Selenium's drags the element
       passed to it.
   * - Start one browser
     - ``WR_set_driver``
     - ``WR_pw_launch``
     - The driver-download and BiDi arguments have no Playwright counterpart
       and are not needed there.
   * - Title assertion, reload
     - ``WR_assert_title``, ``WR_reload`` (``ignore_cache``)
     - ``WR_pw_check_current_page`` (``title``), ``WR_pw_refresh``
     - Reloading without the cache goes through DevTools (``Page.reload``) on
       both, so it is Chromium only.
   * - Keyboard
     - ``WR_press_keys``; ``WR_send_keys``, ``WR_press_key``,
       ``WR_release_key`` then ``WR_perform``
     - ``WR_pw_keyboard_press`` / ``_type`` / ``_down`` / ``_up``
     - Key names differ (``ENTER`` and ``Enter``). Selenium shifts the keys
       typed while Shift is held; Playwright does not.
   * - Mouse at the pointer, pause in a chain
     - ``WR_left_click``, ``WR_right_click``, ``WR_left_double_click``,
       ``WR_left_click_and_hold``, ``WR_release`` (without an element),
       ``WR_pause``, then ``WR_perform``
     - ``WR_pw_mouse_down`` / ``WR_pw_mouse_up``, ``WR_pw_wait_for_timeout``
     - Selenium's also take the name of a recorded ``TestObject``;
       Playwright's act where the pointer is. Seconds on Selenium,
       milliseconds on Playwright.
   * - Origin storage
     - ``WR_clear_origin_storage``
     - ``WR_pw_cdp`` (``Storage.clearDataForOrigin``)
     - Chromium only on both.
   * - Commands that read the page (audits, harvests, budgets, mocks …)
     - Named after their library, such as ``WR_sri_verify_page``,
       ``WR_inp_tracker_install``, ``WR_geo_locale_apply``,
       ``WR_touch_gesture_dispatch``
     - The same commands
     - They act on whichever browser is open (see "Commands for either
       backend" below).
   * - Init script, blocked URLs
     - ``WR_add_script_to_evaluate_on_new_document``, ``WR_block_urls`` /
       ``WR_unblock_urls`` (CDP)
     - ``WR_pw_add_init_script``, ``WR_pw_block_urls`` / ``WR_pw_unblock_urls``
     - Selenium's are Chromium-only. Patterns use ``*`` for anything on both.
       On Playwright both carry over to rebuilt contexts; both init-script
       commands are behind the arbitrary-script gate.
   * - Frames
     - ``WR_switch``, ``WR_iframe_switch_chain``,
       ``WR_iframe_back_to_default``
     - ``WR_pw_switch_to_frame`` (a selector or a list for nested iframes),
       ``WR_pw_switch_to_parent_frame``, ``WR_pw_switch_to_main_frame``
     - The same model on both: the selector commands act in the selected
       frame until you switch back; on Playwright a navigation or a page
       switch also returns to the page. Mouse, keyboard and screenshots stay
       page-level.
   * - Device emulation
     - ``WR_set_device_metrics`` + ``WR_set_user_agent``
     - ``WR_pw_emulate``, ``WR_pw_list_devices``
     - Selenium's form is Chromium-only (CDP) and has no named devices.
   * - Geolocation, timezone, locale
     - ``WR_set_geolocation``, ``WR_set_timezone``, ``WR_set_locale``
     - ``WR_pw_set_geolocation``, ``WR_pw_set_timezone``,
       ``WR_pw_set_locale``
     - ``WR_pw_clear_geolocation`` clears the override (Selenium:
       ``WR_clear_geolocation_override``). Selenium's are Chromium-only (CDP). ``WR_pw_set_timezone`` and
       ``WR_pw_set_locale`` rebuild the Playwright context: cookies,
       localStorage and the current page's URL carry over, other open pages
       close.
   * - User agent, extra headers, other context options
     - ``WR_set_user_agent``, ``WR_set_extra_http_headers`` (CDP)
     - ``WR_pw_set_user_agent``, ``WR_pw_set_extra_http_headers``,
       ``WR_pw_set_context_options`` (any ``browser.new_context`` option),
       ``WR_pw_launch`` with ``context_options``
     - Selenium's are Chromium-only. Playwright keeps one merged set of
       context options, so each setting leaves the others in place. Extra
       headers replace the ones before on Selenium unless ``merge`` is true,
       and add to them on Playwright unless ``replace`` is true.
   * - Downloads, cache
     - ``WR_set_download_directory`` + ``WR_wait_for_download``,
       ``WR_set_cache_disabled`` (CDP)
     - ``WR_pw_download(selector, save_to)`` (clicks and saves in one step),
       ``WR_pw_set_cache_disabled``
     - Playwright's cache switch works on every browser: any active route
       turns the HTTP cache off.
   * - Visual regression, recorder, callbacks
     - ``WR_visual_capture_baseline``, ``WR_visual_compare``,
       ``WR_recorder_start`` / ``_stop`` / ``_pull_events`` / ``_save``; the
       callback executor
     - ``WR_pw_visual_capture_baseline``, ``WR_pw_visual_compare``,
       ``WR_pw_recorder_start`` / ``_stop`` / ``_pull_events`` / ``_save``;
       every ``WR_pw_*`` command is also a callback trigger
     - Same behaviour: the same comparison and recorder script run on the
       Playwright page.
   * - Console, JavaScript errors, responses, DOM mutations
     - ``WR_event_capture_start`` (``dom_mutations=True`` for DOM changes),
       ``WR_event_capture_stop`` / ``_clear``, ``WR_console_messages``,
       ``WR_network_responses``, ``WR_dom_mutations``,
       ``WR_assert_no_console_errors``, ``WR_assert_no_5xx``,
       ``WR_assert_no_4xx_or_5xx`` (BiDi)
     - ``WR_pw_event_capture_start`` / ``_stop`` / ``_clear``,
       ``WR_pw_console_messages``, ``WR_pw_network_responses``,
       ``WR_pw_assert_no_console_errors``, ``WR_pw_assert_no_5xx``,
       ``WR_pw_assert_no_4xx_or_5xx``
     - Selenium's need a driver started with ``enable_bidi=True`` and work on
       Chrome and Firefox. JavaScript errors land in the console list as
       ``error``. DOM mutations are Selenium-only.
   * - HAR
     - ``WR_start_har_recording``, ``WR_stop_har_recording(har_path)`` (BiDi)
     - ``WR_pw_start_har_recording(har_path)``, ``WR_pw_stop_har_recording``
     - Selenium's HAR has headers, status and timings but no bodies (BiDi
       events carry none); Playwright's can embed them.
   * - Response mocks
     - ``WR_route_mock``, ``WR_route_mock_json``, ``WR_route_unmock``,
       ``WR_route_clear`` (BiDi)
     - ``WR_pw_route_mock``, ``WR_pw_route_mock_json``, ``WR_pw_route_unmock``,
       ``WR_pw_route_clear``
     - Selenium takes an exact URL, ``*/path`` or ``**/path`` (that path on
       any host), or a dict of URL parts (``hostname``, ``pathname`` …);
       Playwright takes any glob. On Selenium a mock of the page's own document
       blocks the navigation that loads it, so mock what the page fetches.
   * - Throttling, raw CDP
     - ``WR_throttle``, ``WR_set_network_conditions``,
       ``WR_execute_cdp_cmd``, ``WR_cdp``
     - ``WR_pw_throttle``, ``WR_pw_cdp``
     - Chromium only on both.
   * - Storage, service workers, shadow DOM, upload, self-healing, axe,
       performance
     - ``WR_local_storage_*``, ``WR_session_storage_*``, ``WR_sw_*``,
       ``WR_shadow_query``, ``WR_upload_file``, ``WR_find_with_healing``,
       ``WR_a11y_run_audit``, ``WR_perf_collect``
     - The same names with ``WR_pw_`` in front (``WR_pw_shadow_query``,
       ``WR_pw_a11y_run_audit`` …)
     - Same behaviour.

Only on Selenium
----------------

* Internet Explorer and the real Safari. Playwright's WebKit is not Safari.
* Selenium Grid (``WR_start_remote_driver``)
* Appium sessions (``WR_appium_*``)
* The position and size of the window (``WR_maximize_window``, ``WR_minimize_window``, ``WR_fullscreen_window``,
  ``WR_set_window_position``, ``WR_set_window_rect``). Playwright sets the size of the page instead, with
  ``WR_pw_set_viewport_size``.

Only on Playwright
------------------

* WebKit
* Traces and video (``WR_pw_tracing_start`` / ``WR_pw_tracing_stop``, ``WR_pw_video_start`` / ``WR_pw_video_stop``)
* Finding elements as a user would, with ``WR_pw_find_by``: by ``role``, ``text``, ``label``, ``placeholder``,
  ``alt_text``, ``title`` or ``test_id``

Commands for either backend
---------------------------

Library commands that read or change the page, such as audits, budgets and mocks, use the browser that is open. When both are
open, they use Selenium, or Playwright if the run was started with ``--backend playwright``.

A few need Selenium and say so when only a Playwright page is open: ``WR_multi_tab_*``, ``WR_bidi_backend_subscribe``,
``WR_cdp_tap_start``, ``WR_console_error_budget_page``, ``WR_dismiss_cookie_consent``, and the ``WR_ac_*`` commands that act on
the browser window.

On Playwright, ``set_window_size`` inside such a command sets the size of the page, and asynchronous scripts have no 30-second
limit. Commands that use DevTools need Chromium on both backends.

Selenium Grid
-------------

.. code-block:: json

    [
      ["WR_start_remote_driver", {"hub_url": "http://grid.example:4444", "capabilities": {"browserName": "chrome"}}],
      ["WR_to_url", {"url": "https://example.com"}],
      ["WR_quit_all"]
    ]

The browser becomes the current one, and the other ``WR_*`` commands use it. ``docker/docker-compose.yml`` starts a Grid for
trying this (:doc:`../ci/ci_doc`).

Phones and tablets with Appium
------------------------------

Install ``Appium-Python-Client`` and start an Appium server. ``WR_appium_start`` takes its address and the capabilities:

.. code-block:: json

    [
      ["WR_appium_start", {
        "server_url": "http://127.0.0.1:4723",
        "capabilities": {
          "platformName": "Android",
          "appium:automationName": "UiAutomator2",
          "appium:deviceName": "Pixel 8",
          "browserName": "Chrome"
        }
      }],
      ["WR_to_url", {"url": "https://example.com"}],
      ["WR_appium_quit"]
    ]

``WR_appium_android_caps`` and ``WR_appium_ios_caps`` build capabilities. ``appium_integration.gestures`` in
``je_web_runner.utils`` has ``swipe``, ``scroll``, ``long_press``, ``pinch`` and ``double_tap``.
