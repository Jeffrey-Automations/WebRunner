快速開始
========

測試有兩種寫法：動作檔，或 Python。兩者使用相同的指令，也可以混用。

動作檔
------

將以下內容存成 ``hello.json``：

.. code-block:: json

    [
      ["WR_new_driver", {"webdriver_name": "chrome", "options": ["--headless=new"]}],
      ["WR_to_url", {"url": "https://www.selenium.dev/selenium/web/web-form.html"}],
      ["WR_assert_title", {"value": "Web form"}],
      ["WR_find_element_by", {"selector": "#my-text-id"}],
      ["WR_element_input", {"input_value": "hello"}],
      ["WR_element_submit"],
      ["WR_wait_for_element", {"selector": "#message"}],
      ["WR_capture", {"name": "message", "action": ["WR_element_inner_text"]}],
      ["WR_assert_var", {"var": "message", "op": "eq", "value": "Received!"}],
      ["WR_quit_all"]
    ]

執行：

.. code-block:: bash

    webrunner -e hello.json --report hello

指令會印出每個動作與結果，並寫出 ``hello.html``、``hello_junit.xml`` 以及 JSON 和 XML 報告。有動作失敗時，結束代碼為 1。
``python -m je_web_runner`` 接受相同的旗標。

移除 ``"options"`` 就能看到瀏覽器的操作過程。

用 Python 做同樣的事
--------------------

.. code-block:: python

    from je_web_runner import TestObject, get_webdriver_manager, web_element_wrapper

    manager = get_webdriver_manager("chrome", options=["--headless=new"])
    browser = manager.webdriver_wrapper

    browser.to_url("https://www.selenium.dev/selenium/web/web-form.html")
    browser.find_element(TestObject("#my-text-id", "css selector"))
    web_element_wrapper.input_to_element("hello")
    web_element_wrapper.submit()

    browser.wait_for_element("#message")
    print(web_element_wrapper.inner_text())     # Received!

    manager.quit()

``find_element`` 會把找到的元素設為目前元素，``web_element_wrapper`` 則操作目前元素。

從 Python 執行動作
------------------

.. code-block:: python

    from je_web_runner import execute_action, execute_files, execute_one

    results = execute_action([
        ["WR_new_driver", {"webdriver_name": "chrome"}],
        ["WR_to_url", {"url": "https://example.com"}],
    ])
    title = execute_one(["WR_get_title"])     # 回傳結果，動作失敗時拋出例外
    execute_one(["WR_quit_all"])

    execute_files(["hello.json"])

``execute_action`` 會記下失敗並繼續下一個動作，``execute_one`` 則拋出例外。

輸入與點擊
----------

先找到元素，再操作它：

.. code-block:: json

    [
      ["WR_find_element_by", {"selector": "#user"}],
      ["WR_element_input", {"input_value": "alice"}],
      ["WR_find_element_by", {"selector": "button[type=submit]"}],
      ["WR_element_click"],
      ["WR_wait_for_url", {"pattern": "/dashboard", "timeout": 10}]
    ]

等待時，請用 ``WR_wait_for_element``、``WR_wait_for_url`` 或 ``WR_wait_for_title`` 等待明確的條件，不要用 ``WR_sleep``。

使用 Playwright
---------------

.. code-block:: bash

    pip install playwright
    python -m playwright install chromium
    webrunner -e hello.json --backend playwright

檔案會在執行前翻譯。請見 :doc:`../backends/backends_doc`。

下一步
------

* :doc:`../create_project/create_project_doc`：建立含範例、schema 與 CI 工作流程的專案。
* :doc:`../action_executor/action_executor_doc`：變數、條件、迴圈、setup 與 teardown。
* :doc:`../cli/cli_doc`：標籤、平行執行、分片與報告。
