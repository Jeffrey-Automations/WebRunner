WebDriver wrapper
=================

``WebDriverWrapper`` holds the browser and everything you can do with it: navigate, find elements, wait, use mouse and
keyboard, and more. Get it from the manager, or import the shared instance:

.. code-block:: python

    from je_web_runner import get_webdriver_manager

    manager = get_webdriver_manager("chrome")
    wrapper = manager.webdriver_wrapper        # the same object as webdriver_wrapper_instance

Every method has a command. Most have the method's name with ``WR_`` in front: ``set_timezone`` is ``WR_set_timezone``.
``docs/reference/command_reference.md`` in the repository lists them all.

A call that fails raises the Selenium error, after it was logged and recorded.

.. contents:: On this page
   :local:
   :depth: 1

Navigation
----------

.. code-block:: python

    wrapper.to_url("https://example.com")
    wrapper.back()
    wrapper.forward()
    wrapper.refresh()
    wrapper.reload(ignore_cache=True)      # Chromium only with ignore_cache

    wrapper.get_current_url()
    wrapper.get_title()
    wrapper.get_page_source()

Finding elements
----------------

.. code-block:: python

    from je_web_runner import TestObject

    wrapper.find_element_by("#user")                      # CSS selector
    wrapper.find_element_by("//button[1]", by="xpath")
    wrapper.find_element(TestObject("user", "id"))
    wrapper.find_element_with_test_object_record("user")  # saved by name

``find_elements_by``, ``find_elements`` and ``find_elements_with_test_object_record`` find all matches.

A single match becomes the current element, which :doc:`../web_element/web_element_doc` works on.
:doc:`../test_object/test_object_doc` explains test objects and saved names.

Waiting
-------

.. code-block:: python

    wrapper.wait_for_element("#result", timeout=10, state="visible")
    wrapper.wait_for_url("/dashboard", timeout=10)
    wrapper.wait_for_title("Dashboard", timeout=10)
    wrapper.wait_for_ready_state(timeout=30)

``state`` is ``present``, ``visible``, ``clickable`` or ``hidden``. The patterns for URL and title match a part of the
text. All times are seconds.

For another condition, use ``explict_wait`` with a function that receives the driver:

.. code-block:: python

    from selenium.webdriver.support import expected_conditions

    wrapper.explict_wait(10, expected_conditions.number_of_windows_to_be(2))
    wrapper.explict_wait(10, expected_conditions.alert_is_present(), until_type=False)   # until it is gone

.. code-block:: python

    wrapper.implicitly_wait(5)           # how long every search waits for an element
    wrapper.set_page_load_timeout(60)
    wrapper.set_script_timeout(30)

Mouse and keyboard
------------------

These methods queue an action. ``perform`` runs the queue:

.. code-block:: python

    wrapper.move_to_element(element)
    wrapper.left_click()
    wrapper.send_keys("hello")
    wrapper.perform()

.. list-table::
   :header-rows: 1
   :widths: 24 76

   * - Group
     - Methods
   * - Clicks
     - ``left_click``, ``right_click``, ``left_double_click``, ``left_click_and_hold``, ``release``. They take an element,
       or act at the pointer without one.
   * - Moving
     - ``move_to_element(target_element)``, ``move_to_element_with_offset(target_element, offset_x, offset_y)``,
       ``move_by_offset(offset_x, offset_y)``
   * - Dragging
     - ``drag_and_drop(web_element, target_element)``, ``drag_and_drop_offset(web_element, target_x, target_y)``
   * - Keyboard
     - ``press_key``, ``release_key``, ``send_keys(keys_to_send)``, ``send_keys_to_element(element, keys_to_send)``
   * - The queue
     - ``perform()``, ``reset_actions()``, ``pause(seconds)``, ``scroll(scroll_x, scroll_y)``

Most have a variant for saved names, ending in ``_with_test_object``, such as
``drag_and_drop_with_test_object("card", "column")``. In an action file the plain commands take the saved name:
``["WR_left_click", {"element_name": "menu"}]``.

For simple cases, the element wrapper's ``click_element``, ``hover`` and ``input_to_element`` act at once and need no
``perform``. So does ``WR_press_keys``.

Windows, tabs, frames and dialogs
---------------------------------

.. code-block:: python

    wrapper.new_window("tab")                  # or "window"
    wrapper.switch_to_window_by_url("checkout")
    wrapper.switch_to_window_by_title("Order")
    wrapper.get_window_handles()
    wrapper.close_window()                     # closes this tab only

    wrapper.switch("frame", "frame_name")
    wrapper.switch("parent_frame")
    wrapper.switch("default_content")

    wrapper.alert_text()
    wrapper.alert_accept()                     # alert_accept("text") answers a prompt
    wrapper.alert_dismiss()

``switch`` also accepts ``window`` with a handle, ``active_element`` and ``alert``. The two ``switch_to_window_by_*``
methods match a part of the text, and stay in the current tab when nothing matches.

.. code-block:: python

    wrapper.maximize_window()
    wrapper.minimize_window()
    wrapper.fullscreen_window()
    wrapper.set_window_size(1920, 1080)
    wrapper.set_window_position(0, 0)
    wrapper.set_window_rect(x=0, y=0, width=1920, height=1080)
    wrapper.get_window_rect()
    wrapper.bring_to_front()

Scrolling
---------

.. code-block:: python

    wrapper.scroll_to_element(element)
    wrapper.scroll_to_top()
    wrapper.scroll_to_bottom()

Cookies and storage
-------------------

.. code-block:: python

    wrapper.get_cookies()
    wrapper.get_cookie("session_id")
    wrapper.add_cookie({"name": "key", "value": "val"})
    wrapper.delete_cookie("session_id")
    wrapper.delete_all_cookies()

Save a login and use it again later. Open the site first, because a browser accepts cookies only for the page it shows:

.. code-block:: python

    wrapper.save_cookies("cookies.json")

    wrapper.to_url("https://example.com/")
    wrapper.load_cookies("cookies.json")       # returns how many were set
    wrapper.refresh()

The file contains the session. Keep it out of version control. ``clear_origin_storage(origin)`` removes cookies, storage
and caches of a site (Chromium only).

JavaScript
----------

.. code-block:: python

    title = wrapper.execute_script("return document.title")
    wrapper.execute_script("arguments[0].scrollIntoView()", element)
    wrapper.execute_async_script("const done = arguments[0]; setTimeout(() => done('ready'), 100)")

Pass values as arguments. Do not build the script text from them.

Screenshots, PDF and logs
-------------------------

.. code-block:: python

    wrapper.save_screenshot("page.png")
    wrapper.save_full_page_screenshot("full.png")     # Chromium only
    wrapper.print_page("page.pdf")
    wrapper.get_screenshot_as_png()                   # bytes
    wrapper.get_screenshot_as_base64()                # text
    wrapper.get_log("browser")                        # Chromium only

Emulation and network
---------------------

These use the DevTools protocol and work only on Chromium browsers.

.. code-block:: python

    wrapper.emulate_device("iPhone 15 Pro")           # wrapper.list_devices() prints the names
    wrapper.set_device_metrics(390, 844, device_scale_factor=3, mobile=True)
    wrapper.clear_device_metrics()
    wrapper.set_user_agent("my-agent")
    wrapper.set_timezone("Asia/Tokyo")
    wrapper.set_locale("ja-JP")
    wrapper.set_geolocation(35.68, 139.69, accuracy=50)
    wrapper.clear_geolocation_override()
    wrapper.grant_permissions(["geolocation"], origin="https://example.com")
    wrapper.clear_permissions()
    wrapper.clock_freeze("2026-01-01T00:00:00Z")

    wrapper.set_extra_http_headers({"X-Run": "ci-123"})
    wrapper.set_network_conditions(offline=False, latency=200, download_throughput=50_000, upload_throughput=10_000)
    wrapper.block_urls(["*.doubleclick.net/*"])
    wrapper.unblock_urls()
    wrapper.set_cache_disabled(True)
    wrapper.set_download_directory("downloads")       # needed for downloads in a headless browser

    wrapper.add_script_to_evaluate_on_new_document("window.isTest = true;")
    wrapper.execute_cdp_cmd("Page.bringToFront")

To answer requests yourself, use ``WR_route_mock`` (:doc:`../backends/backends_doc`). The lower-level
``enable_fetch_interception``, ``continue_request``, ``fulfill_request``, ``fail_request`` and
``disable_fetch_interception`` send the ``Fetch`` commands. You have to receive the events yourself with
``CDPEventListener`` (:doc:`../browser_internals/browser_internals_doc`).

Console messages
----------------

Start the browser with W3C BiDi turned on:

.. code-block:: python

    manager = get_webdriver_manager("chrome", enable_bidi=True)
    wrapper = manager.webdriver_wrapper

    subscription = wrapper.add_console_listener(lambda entry: print(entry.text))
    errors = wrapper.add_js_error_listener(lambda entry: print(entry.text))
    wrapper.remove_console_listener(subscription)
    wrapper.remove_js_error_listener(errors)

Without BiDi these raise ``WebRunnerException``.

Checking the browser
--------------------

.. code-block:: python

    wrapper.check_current_webdriver({"title": "Example Domain"})

See :doc:`../assertion/assertion_doc`.
