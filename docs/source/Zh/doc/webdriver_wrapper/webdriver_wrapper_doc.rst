WebDriver 包裝器
================

``WebDriverWrapper`` 掌管瀏覽器與所有操作：導覽、尋找元素、等待、滑鼠與鍵盤等等。可以從管理器取得，或匯入共用的實例：

.. code-block:: python

    from je_web_runner import get_webdriver_manager

    manager = get_webdriver_manager("chrome")
    wrapper = manager.webdriver_wrapper        # 與 webdriver_wrapper_instance 是同一個物件

每個方法都有對應的指令，大多是在方法名稱前加上 ``WR_``：``set_timezone`` 就是 ``WR_set_timezone``。儲存庫的
``docs/reference/command_reference.md`` 列出全部指令。

呼叫失敗時，會先記入日誌與測試紀錄，再拋出 Selenium 的錯誤。

.. contents:: 本頁內容
   :local:
   :depth: 1

導覽
----

.. code-block:: python

    wrapper.to_url("https://example.com")
    wrapper.back()
    wrapper.forward()
    wrapper.refresh()
    wrapper.reload(ignore_cache=True)      # 使用 ignore_cache 時只支援 Chromium

    wrapper.get_current_url()
    wrapper.get_title()
    wrapper.get_page_source()

尋找元素
--------

.. code-block:: python

    from je_web_runner import TestObject

    wrapper.find_element_by("#user")                      # CSS 選擇器
    wrapper.find_element_by("//button[1]", by="xpath")
    wrapper.find_element(TestObject("user", "id"))
    wrapper.find_element_with_test_object_record("user")  # 以已存名稱尋找

``find_elements_by``、``find_elements`` 與 ``find_elements_with_test_object_record`` 會找出所有符合的元素。

找到的單一元素會成為目前元素，由 :doc:`../web_element/web_element_doc` 操作。測試物件與已存名稱請見
:doc:`../test_object/test_object_doc`。

等待
----

.. code-block:: python

    wrapper.wait_for_element("#result", timeout=10, state="visible")
    wrapper.wait_for_url("/dashboard", timeout=10)
    wrapper.wait_for_title("Dashboard", timeout=10)
    wrapper.wait_for_ready_state(timeout=30)

``state`` 可為 ``present``、``visible``、``clickable`` 或 ``hidden``。網址與標題的樣式比對部分文字。所有時間的單位都是秒。

其他條件請用 ``explict_wait``，並傳入接收 driver 的函式：

.. code-block:: python

    from selenium.webdriver.support import expected_conditions

    wrapper.explict_wait(10, expected_conditions.number_of_windows_to_be(2))
    wrapper.explict_wait(10, expected_conditions.alert_is_present(), until_type=False)   # 直到它消失

.. code-block:: python

    wrapper.implicitly_wait(5)           # 每次尋找元素時最多等待多久
    wrapper.set_page_load_timeout(60)
    wrapper.set_script_timeout(30)

滑鼠與鍵盤
----------

以下方法會把動作排入佇列，由 ``perform`` 執行：

.. code-block:: python

    wrapper.move_to_element(element)
    wrapper.left_click()
    wrapper.send_keys("hello")
    wrapper.perform()

.. list-table::
   :header-rows: 1
   :widths: 24 76

   * - 類別
     - 方法
   * - 點擊
     - ``left_click``、``right_click``、``left_double_click``、``left_click_and_hold``、``release``。可傳入元素，沒有傳入時作用於指標所在位置。
   * - 移動
     - ``move_to_element(target_element)``、``move_to_element_with_offset(target_element, offset_x, offset_y)``、
       ``move_by_offset(offset_x, offset_y)``
   * - 拖曳
     - ``drag_and_drop(web_element, target_element)``、``drag_and_drop_offset(web_element, target_x, target_y)``
   * - 鍵盤
     - ``press_key``、``release_key``、``send_keys(keys_to_send)``、``send_keys_to_element(element, keys_to_send)``
   * - 佇列
     - ``perform()``、``reset_actions()``、``pause(seconds)``、``scroll(scroll_x, scroll_y)``

大多數方法都有使用已存名稱的版本，名稱以 ``_with_test_object`` 結尾，例如 ``drag_and_drop_with_test_object("card", "column")``。在動作檔中，一般的指令就接受已存名稱：
``["WR_left_click", {"element_name": "menu"}]``。

簡單的操作請用元素包裝器的 ``click_element``、``hover`` 與 ``input_to_element``，它們立即執行，不需要 ``perform``。``WR_press_keys`` 也是如此。

視窗、分頁、框架與對話框
------------------------

.. code-block:: python

    wrapper.new_window("tab")                  # 或 "window"
    wrapper.switch_to_window_by_url("checkout")
    wrapper.switch_to_window_by_title("Order")
    wrapper.get_window_handles()
    wrapper.close_window()                     # 只關閉這個分頁

    wrapper.switch("frame", "frame_name")
    wrapper.switch("parent_frame")
    wrapper.switch("default_content")

    wrapper.alert_text()
    wrapper.alert_accept()                     # alert_accept("text") 可回答 prompt
    wrapper.alert_dismiss()

``switch`` 也接受 ``window`` 加上 handle、``active_element`` 與 ``alert``。兩個 ``switch_to_window_by_*`` 方法比對部分文字，沒有符合時停留在目前分頁。

.. code-block:: python

    wrapper.maximize_window()
    wrapper.minimize_window()
    wrapper.fullscreen_window()
    wrapper.set_window_size(1920, 1080)
    wrapper.set_window_position(0, 0)
    wrapper.set_window_rect(x=0, y=0, width=1920, height=1080)
    wrapper.get_window_rect()
    wrapper.bring_to_front()

捲動
----

.. code-block:: python

    wrapper.scroll_to_element(element)
    wrapper.scroll_to_top()
    wrapper.scroll_to_bottom()

Cookie 與儲存空間
-----------------

.. code-block:: python

    wrapper.get_cookies()
    wrapper.get_cookie("session_id")
    wrapper.add_cookie({"name": "key", "value": "val"})
    wrapper.delete_cookie("session_id")
    wrapper.delete_all_cookies()

保存登入狀態供之後使用。瀏覽器只接受目前頁面的 cookie，所以請先開啟該網站：

.. code-block:: python

    wrapper.save_cookies("cookies.json")

    wrapper.to_url("https://example.com/")
    wrapper.load_cookies("cookies.json")       # 回傳設定了幾個
    wrapper.refresh()

檔案中含有工作階段，請勿放入版本控制。``clear_origin_storage(origin)`` 會清除網站的 cookie、儲存空間與快取（只支援 Chromium）。

JavaScript
----------

.. code-block:: python

    title = wrapper.execute_script("return document.title")
    wrapper.execute_script("arguments[0].scrollIntoView()", element)
    wrapper.execute_async_script("const done = arguments[0]; setTimeout(() => done('ready'), 100)")

請以引數傳入值，不要用值組出指令碼文字。

截圖、PDF 與日誌
----------------

.. code-block:: python

    wrapper.save_screenshot("page.png")
    wrapper.save_full_page_screenshot("full.png")     # 只支援 Chromium
    wrapper.print_page("page.pdf")
    wrapper.get_screenshot_as_png()                   # bytes
    wrapper.get_screenshot_as_base64()                # 文字
    wrapper.get_log("browser")                        # 只支援 Chromium

模擬與網路
----------

以下方法使用 DevTools 協定，只支援 Chromium 系列瀏覽器。

.. code-block:: python

    wrapper.emulate_device("iPhone 15 Pro")           # wrapper.list_devices() 會印出名稱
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
    wrapper.set_download_directory("downloads")       # 無頭瀏覽器下載檔案時需要

    wrapper.add_script_to_evaluate_on_new_document("window.isTest = true;")
    wrapper.execute_cdp_cmd("Page.bringToFront")

要自行回應請求，請使用 ``WR_route_mock`` （:doc:`../backends/backends_doc`）。較低階的 ``enable_fetch_interception``、``continue_request``、``fulfill_request``、
``fail_request`` 與 ``disable_fetch_interception`` 會送出 ``Fetch`` 命令，事件則需要以 ``CDPEventListener`` 自行接收
（:doc:`../browser_internals/browser_internals_doc`）。

主控台訊息
----------

啟動瀏覽器時請啟用 W3C BiDi：

.. code-block:: python

    manager = get_webdriver_manager("chrome", enable_bidi=True)
    wrapper = manager.webdriver_wrapper

    subscription = wrapper.add_console_listener(lambda entry: print(entry.text))
    errors = wrapper.add_js_error_listener(lambda entry: print(entry.text))
    wrapper.remove_console_listener(subscription)
    wrapper.remove_js_error_listener(errors)

沒有啟用 BiDi 時，這些方法會拋出 ``WebRunnerException``。

檢查瀏覽器
----------

.. code-block:: python

    wrapper.check_current_webdriver({"title": "Example Domain"})

請見 :doc:`../assertion/assertion_doc`。
