瀏覽器內部功能
==============

直接使用一般指令碰不到的瀏覽器功能。函式名稱都相對於 ``je_web_runner.utils``。

.. list-table::
   :header-rows: 1
   :widths: 24 38 38

   * - 主題
     - 指令
     - 說明
   * - DevTools（CDP）
     - ``WR_cdp``、``WR_execute_cdp_cmd``、``WR_pw_cdp``
     - 只支援 Chromium。指令碼閘門關閉時會被拒絕。需要 ``Network`` domain 的設定（例如
       ``Network.setExtraHTTPHeaders``）會自動先啟用它。
   * - 儲存空間
     - ``WR_local_storage_*``、``WR_session_storage_*``、``WR_indexed_db_drop``
     - 有 ``WR_pw_`` 開頭的同名指令
   * - Service worker
     - ``WR_sw_unregister``、``WR_sw_clear_caches``、``WR_sw_bypass``
     - 有 ``WR_pw_`` 開頭的同名指令
   * - 主控台與網路
     - ``WR_event_capture_start``、``WR_console_messages``、``WR_network_responses``
     - Selenium 需要以 ``enable_bidi`` 啟動瀏覽器
   * - Shadow DOM
     - ``WR_shadow_query``、``WR_pw_shadow_query``
     - 由外到內列出各 host 的選擇器，最後一個是最內層 shadow root 中的元素
   * - 框架
     - ``WR_iframe_switch_chain``、``WR_pw_switch_to_frame``
     - 一步進入巢狀框架
   * - 檔案
     - ``WR_upload_file``、``WR_wait_for_download``、``WR_pw_download``
     - 在 Selenium 上需先設定 ``WR_set_download_directory``
   * - 擴充功能
     - ``WR_chrome_options_with_extension``、``WR_pw_launch_persistent``
     - Chromium
   * - 通行金鑰
     - ``WR_webauthn_enable``、``WR_webauthn_add_credential``
     - 虛擬驗證器，只支援 Chromium

裝置、地點與分頁
----------------

.. list-table::
   :header-rows: 1
   :widths: 48 52

   * - 函式或指令
     - 用途
   * - ``WR_emulate_device``、``WR_pw_emulate``
     - 模擬指定名稱的手機或平板；``WR_list_devices`` 會印出名稱
   * - ``device_emulation.presets.apply_to_chrome_options(options, name)``
     - 對自行建立的 Chrome 選項做同樣的事
   * - ``WR_geo_locale_apply``
     - 一次設定位置、時區與語言
   * - ``multi_tab.choreographer.TabChoreographer()`` （``WR_multi_tab_*``）
     - 為分頁命名，並依名稱切換。只支援 Selenium。

錄製與比較
----------

.. list-table::
   :header-rows: 1
   :widths: 48 52

   * - 函式或類別
     - 用途
   * - ``cdp_tap.tap.CdpRecorder(path).attach(driver)``、``CdpReplayer``
     - 將每個 CDP 呼叫寫入檔案並重播
   * - ``cross_browser.parity.diff_runs(runs)``、``assert_parity(report)``
     - 比較多個瀏覽器的結果
   * - ``state_diff.diff.capture_state(driver)``、``diff_states(before, after)``
     - 找出 cookie 與儲存空間的變化
   * - ``storybook.visual_snapshots.capture_story_snapshots(...)``
     - 為每個 story 截圖並與基準比較
   * - ``dom_traversal.shadow_pierce.find_first(driver, selector)``
     - 在所有開放的 shadow root 中搜尋

在 Python 中使用 CDP 與 BiDi
----------------------------

``CDPEventListener`` 在背景接收 DevTools 事件，需要 ``websocket-client``：

.. code-block:: python

    from je_web_runner import CDPEventListener

    with CDPEventListener.from_driver(driver) as listener:
        listener.on("Fetch.requestPaused", on_paused)
        listener.send("Fetch.enable", {"patterns": [{"urlPattern": "*"}]})

``record_trace`` 寫出效能 trace，可在 DevTools 的 Performance 面板開啟：

.. code-block:: python

    from je_web_runner import record_trace

    record_trace(driver, "perf.json", categories=["devtools.timeline", "loading"], duration=10.0)

透過 W3C BiDi 的網路處理函式可用於 Chrome、Edge 與 Firefox。請以 ``enable_bidi=True`` 啟動瀏覽器：

.. code-block:: python

    from je_web_runner import bidi_add_request_handler, bidi_clear_network_handlers

    bidi_add_request_handler(driver, lambda request: print(request.url))
    bidi_clear_network_handlers(driver)
