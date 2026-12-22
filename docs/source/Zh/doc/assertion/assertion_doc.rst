斷言
====

斷言不成立時會拋出 ``WebRunnerAssertException``。在動作檔裡，這會讓該動作失敗，命令列則以狀態 1 結束。

在動作檔中使用
--------------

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

   * - 指令
     - 檢查內容
   * - ``WR_assert_title``
     - 標題等於 ``value``
   * - ``WR_check_current_webdriver``
     - ``check_dict`` 的每個鍵與瀏覽器的狀態
   * - ``WR_element_assert``
     - ``check_dict`` 的每個鍵與目前元素的狀態
   * - ``WR_assert_var``
     - 用運算子檢查變數：``eq``、``ne``、``gt``、``ge``、``lt``、``le``、``contains``、``in``、
       ``startswith``、``endswith``、``exists``、``truthy``、``falsy``
   * - ``WR_http_assert_status``、``WR_http_assert_json_contains``
     - 最近一次的 HTTP 回應
   * - ``WR_fail``
     - 不檢查，直接以 ``message`` 失敗

``WR_check_current_webdriver`` 與 ``WR_element_assert`` 只比對是否相等。要檢查其他條件，例如部分文字或某個
屬性，先用 ``WR_capture`` 存下值，再用 ``WR_assert_var`` 檢查。

.. note::

   報告列出的是對瀏覽器的呼叫。``WR_check_current_webdriver`` 與 ``WR_element_assert`` 失敗時會出現在報告裡；
   ``WR_assert_title``、``WR_assert_var``、``WR_fail`` 與 HTTP 斷言失敗時不會，只會出現在輸出、``execute_action``
   的結果與結束狀態中。請見 :doc:`../test_record/test_record_doc`。

可以檢查的鍵
------------

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - 對象
     - 鍵
   * - 瀏覽器
     - ``name``、``title``、``current_url``、``page_source``、``current_window_handle``、``window_handles``、
       ``capabilities``、``timeouts``、``mobile``、``switch_to``、``file_detector``、``application_cache``、
       ``virtual_authenticator_id``
   * - 元素
     - ``tag_name``、``text``、``size``、``location``、``location_once_scrolled_into_view``、``parent``、``id``

不在這份清單裡的鍵，值一律是 ``None``，所以拿它比對其他值都會失敗。

在 Python 中使用
----------------

.. code-block:: python

    from je_web_runner import web_element_wrapper, webdriver_wrapper_instance

    webdriver_wrapper_instance.check_current_webdriver({"title": "Example Domain"})
    web_element_wrapper.check_current_web_element({"tag_name": "a"})

背後的函式可以用在任何 Selenium driver 或元素上：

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
    check_values(actual, {"status": "ok", "items": 3})     # 實際值放前面

在 Playwright 上
----------------

``WR_pw_check_current_page`` 檢查 ``title``、``url``、``viewport_size`` 與 ``page_count``。
``WR_pw_element_assert`` 檢查 ``tag_name``、``text``、``value``、``visible``、``enabled``、``checked``、``size``
與 ``location``。
