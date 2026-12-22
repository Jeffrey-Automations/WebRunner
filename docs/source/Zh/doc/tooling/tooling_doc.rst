撰寫與維護測試的工具
====================

函式名稱都相對於 ``je_web_runner.utils``。許多功能也是命令列旗標（:doc:`../cli/cli_doc`）。

更快寫出測試
------------

.. list-table::
   :header-rows: 1
   :widths: 48 52

   * - 函式
     - 用途
   * - ``recorder`` （``WR_recorder_start``、``WR_recorder_save``）
     - 將你在瀏覽器中的操作錄成草稿（:doc:`../integrations/integrations_doc`）
   * - ``pom_codegen.codegen.discover_elements_from_html(html)``、``render_pom_module(elements)``
     - 產生 Python 類別，為每個有 test id、id 或 name 的元素建立一個 ``TestObject``
   * - ``md_authoring.markdown_to_actions.parse_markdown(text)``
     - 將以文字寫成的清單轉成動作
   * - ``form_autofill.autofill.plan_fill_actions(fields, fixture)``
     - 產生填寫表單的動作，依名稱、標籤或類型辨識欄位
   * - ``storybook.discovery.discover_stories(source)``、``plan_actions_for_stories``
     - 產生逐一造訪 Storybook story 的動作
   * - ``action_formatter.formatter.format_file(path)``
     - 標準排版，同 ``--format``

``parse_markdown`` 看得懂以下寫法，其他行會變成 ``WR_note``。

.. code-block:: text

    - open https://example.com
    - type "alice" into #user
    - click button[type=submit]
    - wait 1s
    - assert title "Dashboard"
    - press Enter
    - screenshot
    - run template accept_cookies
    - quit

讓測試更穩定
------------

.. list-table::
   :header-rows: 1
   :widths: 48 52

   * - 函式
     - 用途
   * - ``WR_find_with_healing``、``WR_register_fallback_locator``
     - 第一個定位器找不到元素時，改試其他定位器
   * - ``smart_wait.smart_wait.wait_for_fetch_idle(driver)``、``wait_for_spa_route_stable``
     - 等待單頁應用程式載入完成
   * - ``adaptive_retry.policy.run_with_retry(func)``
     - 只重試看起來是暫時性的失敗
   * - ``browser_pool.pool.BrowserPool(factory, size)``
     - 重複使用已啟動的瀏覽器
   * - ``driver_pin.pinner.install_for_browser(pin_file, browser)``
     - 使用檔案中指定的固定驅動程式版本

``WR_sleep`` 等待固定的時間。``seconds`` 為負數或不是數字時，會拋出 ``ValueError``。

只執行相關的測試
----------------

.. code-block:: python

    from je_web_runner.utils.impact_analysis import affected_action_files, build_index

    index = build_index("./actions", cache_path=".webrunner_impact_cache.json")
    print(affected_action_files(index, locators=["primary_cta"]))

索引記錄了哪些檔案使用哪些定位器、網址、範本與指令，``--affected-by`` 與 ``--changed-since`` 都使用它。``coverage_map.coverage.build_coverage_map("./actions")``
列出檔案造訪過的路由，對結果呼叫 ``uncovered(routes)`` 則列出沒有造訪的。

改用 Playwright
---------------

.. list-table::
   :header-rows: 1
   :widths: 48 52

   * - 函式
     - 用途
   * - ``sel_to_pw.translate_for_backend(actions, backend)``
     - ``--backend`` 使用的嚴格翻譯。有無法忠實對應的指令時，拋出 ``BackendTranslationError`` 並全部列出。
   * - ``sel_to_pw.how_translated(command, backend)``
     - 查詢單一指令的處理方式
   * - ``sel_to_pw.translate_action_list(actions)``
     - 較簡單的改寫，將檔案轉成 ``WR_pw_*``，供你之後修改
   * - ``sel_to_pw.translate_python_source(text)``
     - 對 Python 中的 Selenium 程式碼提出建議

其他工具
--------

``bidi_backend.bridge.BidiBridge().subscribe(target, event, callback)`` 可在任一後端監聽主控台與網路事件。
