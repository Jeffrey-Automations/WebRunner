Assertions
==========

An assertion that does not hold raises ``WebRunnerAssertException``. In an action file it fails the action, and the
command line exits with status 1.

In action files
---------------

.. code-block:: json

    [
      ["WR_assert_title", {"value": "Example Domain"}],
      ["WR_check_current_webdriver", {"check_dict": {"current_url": "https://example.com/"}}],
      ["WR_find_element_by", {"selector": "a"}],
      ["WR_element_assert", {"check_dict": {"tag_name": "a"}}],
      ["WR_capture", {"name": "text", "action": ["WR_element_inner_text"]}],
      ["WR_assert_var", {"var": "text", "op": "contains", "value": "more"}]
    ]

.. list-table::
   :header-rows: 1
   :widths: 34 66

   * - Command
     - Checks
   * - ``WR_assert_title``
     - The title equals ``value``
   * - ``WR_check_current_webdriver``
     - Each key of ``check_dict`` against the browser
   * - ``WR_element_assert``
     - Each key of ``check_dict`` against the current element
   * - ``WR_assert_var``
     - A variable against an operator: ``eq``, ``ne``, ``gt``, ``ge``, ``lt``, ``le``, ``contains``, ``in``,
       ``startswith``, ``endswith``, ``exists``, ``truthy``, ``falsy``
   * - ``WR_http_assert_status``, ``WR_http_assert_json_contains``
     - The last HTTP response
   * - ``WR_fail``
     - Nothing: it fails with ``message``

``WR_check_current_webdriver`` and ``WR_element_assert`` compare for equality. For anything else, such as part of a
text or an attribute, store the value with ``WR_capture`` and test it with ``WR_assert_var``.

.. note::

   The reports list calls to the browser. A failed ``WR_check_current_webdriver`` or ``WR_element_assert`` is in them.
   A failed ``WR_assert_title``, ``WR_assert_var``, ``WR_fail`` or HTTP assertion is not: it shows in the output, in the
   result of ``execute_action`` and in the exit status. See :doc:`../test_record/test_record_doc`.

Keys you can check
------------------

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - On
     - Keys
   * - The browser
     - ``name``, ``title``, ``current_url``, ``page_source``, ``current_window_handle``, ``window_handles``,
       ``capabilities``, ``timeouts``, ``mobile``, ``switch_to``, ``file_detector``, ``application_cache``,
       ``virtual_authenticator_id``
   * - An element
     - ``tag_name``, ``text``, ``size``, ``location``, ``location_once_scrolled_into_view``, ``parent``, ``id``

A key that is not in this list has the value ``None``, so checking it for anything else fails.

In Python
---------

.. code-block:: python

    from je_web_runner import web_element_wrapper, webdriver_wrapper_instance

    webdriver_wrapper_instance.check_current_webdriver({"title": "Example Domain"})
    web_element_wrapper.check_current_web_element({"tag_name": "a"})

The functions behind them take any Selenium driver or element:

.. code-block:: python

    from je_web_runner.utils.assert_value.result_check import (
        check_value,
        check_values,
        check_web_element_details,
        check_web_element_value,
        check_webdriver_details,
        check_webdriver_value,
    )

    check_webdriver_value("title", "Example Domain", driver)
    check_webdriver_details(driver, {"title": "Example Domain", "name": "chrome"})
    check_web_element_value("tag_name", "a", element)
    check_web_element_details(element, {"tag_name": "a"})

    actual = {"status": "ok", "items": 3}
    check_value("status", "ok", actual)
    check_values(actual, {"status": "ok", "items": 3})     # the actual values come first

On Playwright
-------------

``WR_pw_check_current_page`` checks ``title``, ``url``, ``viewport_size`` and ``page_count``.
``WR_pw_element_assert`` checks ``tag_name``, ``text``, ``value``, ``visible``, ``enabled``, ``checked``, ``size``
and ``location``.
