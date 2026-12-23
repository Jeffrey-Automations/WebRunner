瀏覽器後端
==========

WebRunner 以 Selenium（預設）或 Playwright 操作瀏覽器。使用哪一個取決於你寫的指令：Selenium 指令以 ``WR_`` 開頭，Playwright 指令以 ``WR_pw_`` 開頭。

.. contents:: 本頁內容
   :local:
   :depth: 1

選擇後端
--------

.. list-table::
   :header-rows: 1
   :widths: 50 50

   * - Selenium
     - Playwright
   * - 隨 WebRunner 安裝
     - 需另外安裝
   * - Chrome、Edge、Firefox、Safari、Internet Explorer
     - Chromium、Firefox、WebKit
   * - Selenium Grid，以及透過 Appium 操作手機
     - 執行過程的 trace 與錄影
   * - 需要自行等待元素
     - 每個動作之前都會等到元素可以使用

使用 Playwright
---------------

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

在 Python 中，使用 ``playwright_wrapper_instance`` 與 ``playwright_element_wrapper``：

.. code-block:: python

    from je_web_runner import playwright_wrapper_instance as page

    page.launch("chromium", headless=True)
    page.to_url("https://example.com")
    page.screenshot("page.png")
    page.quit()

在另一個後端執行相同的檔案
--------------------------

.. code-block:: bash

    webrunner -e hello.json --backend playwright

``--backend`` 會在執行前翻譯每個動作。指令沒有忠實的對應時，WebRunner 會拒絕整個檔案，並在訊息中列出所有這種指令。``--backend selenium`` 則反向翻譯 ``WR_pw_*`` 指令。
不使用瀏覽器的指令維持原樣。由其他指令執行的清單或檔案，會在那個指令執行時才翻譯，所以其中若有無法翻譯的指令，也是到那時才會拒絕。

兩個後端的預設值不同時，翻譯會設定選項以保持檔案原本的意思，例如 cookie 的 ``current_page_only`` 或 ``all_sites``。翻譯需要知道的值必須直接寫出：等待時間、``from_top`` 之類的開關，以及逐鍵輸入的文字（``WR_send_keys``、``WR_pw_keyboard_type``）。
這些地方使用 ``${variable}`` 的檔案會被拒絕；要輸入變數，請用 ``WR_element_input`` 或 ``WR_pw_element_type_text``。

還有三個差異：

* 視窗：headless 的 Selenium 瀏覽器與 Playwright 頁面，一開始的大小不同。版面會影響結果時，請在檔案中設定大小。
* 新分頁：在 Selenium 上，額外 header 與其他 DevTools 設定只屬於設定時所在的分頁；在 Playwright 上則套用到 context 的每個頁面。
* Selector：Playwright 專用的 selector（``text=``、``role=``、``>>``、``:visible``）在 Selenium 上沒有對應，使用它們的檔案會被拒絕。CSS 與 XPath 兩邊都能用。

對應的指令
----------

逾時時間在 Selenium 以秒為單位，在 Playwright 以毫秒為單位。

.. list-table::
   :header-rows: 1
   :widths: 16 30 30 24

   * - 工作
     - Selenium
     - Playwright
     - 差異
   * - 啟動 / 結束
     - ``WR_new_driver``、``WR_quit_all``
     - ``WR_pw_launch``、``WR_pw_quit``
     - Playwright 跑 Chromium、Firefox 或 WebKit，每個瀏覽器一個 context。
   * - 多個瀏覽器
     - 多次 ``WR_new_driver``、``WR_change_index_of_webdriver``、
       ``WR_quit_current``
     - ``WR_pw_new_browser``、``WR_pw_switch_browser``、
       ``WR_pw_close_browser``、``WR_pw_browser_count``
     - 每個 Playwright 瀏覽器保有自己的分頁與設定；共用一個 Playwright
       runtime，``WR_pw_quit`` 會全部關閉。關閉其中一個後，其他瀏覽器的索引在
       Selenium 上不變，在 Playwright 上會往前移，所以 ``--backend`` 會拒絕之後的切換。
   * - 附加、設定檔、遠端
     - ``WR_attach_to_existing_browser``、``WR_chrome_options_with_extension``、
       ``WR_start_remote_driver``
     - ``WR_pw_connect_over_cdp``、``WR_pw_launch_persistent``
       （``extension_paths``）、``WR_pw_connect`` （Playwright browser server）
     - 附加或 persistent 的 Playwright context 選項固定：會重建 context 的
       設定在那裡會拋出例外。結束附加的瀏覽器只會中斷連線。
   * - 導覽
     - ``WR_to_url``、``WR_back``、``WR_forward``、``WR_refresh``
     - ``WR_pw_to_url``、``WR_pw_back``、``WR_pw_forward``、``WR_pw_refresh``
     - ``WR_pw_to_url`` 接受 ``goto`` 的選項，例如 ``wait_until``。
   * - 頁面資訊
     - ``WR_get_current_url``、``WR_get_title``、``WR_get_page_source``
     - ``WR_pw_url``、``WR_pw_title``、``WR_pw_content``
     - 只有名稱不同。
   * - 找已記錄的 ``TestObject``
     - ``WR_find_recorded_element``、``WR_find_recorded_elements``
     - ``WR_pw_find_element_with_test_object_record``、
       ``WR_pw_find_elements_with_test_object_record``
     - ``TestObject`` 會翻譯成 Playwright selector。
   * - 用原始 selector 找
     - ``WR_find_element_by`` / ``WR_find_elements_by`` （``by``：``css
       selector``、``xpath``、``id`` …）
     - ``WR_pw_find_element_by`` / ``WR_pw_find_elements_by``；
       ``WR_pw_find_element`` / ``WR_pw_find_elements``
     - ``_by`` 的兩個指令是對應版本：``by`` 的寫法相同，第一個符合的元素成為目前
       元素，找不到時失敗；``_elements_by`` 只設定元素清單。``WR_pw_find_element``
       與 ``WR_pw_find_elements`` 收 Playwright selector，只回傳找到的元素
       （沒找到時回傳 ``None``）。
   * - 勾選、懸停、元素文字
     - ``WR_element_check``、``WR_element_uncheck``、``WR_element_hover``、
       ``WR_element_inner_text``、``WR_element_inner_html``、
       ``WR_element_is_selected``
     - ``WR_pw_element_check``、``WR_pw_element_uncheck``、
       ``WR_pw_element_hover``、``WR_pw_element_inner_text``、
       ``WR_pw_element_inner_html``、``WR_pw_element_is_checked``
     - ``WR_element_hover`` 立即移動滑鼠；``WR_move_to_element`` 要等
       ``WR_perform``。
   * - JavaScript 對話框
     - ``WR_alert_accept`` （``prompt_text``）、``WR_alert_dismiss``、
       ``WR_alert_text``：回應已開啟的對話框
     - ``WR_pw_set_dialog_policy``、``WR_pw_last_dialog``：在對話框出現前決定
     - Playwright 會關閉沒人預先處理的對話框，所以回應要事先設定。
   * - 具名裝置、權限、假時鐘
     - ``WR_emulate_device`` / ``WR_list_devices``、
       ``WR_grant_permissions`` / ``WR_clear_permissions``、
       ``WR_clock_freeze``
     - ``WR_pw_emulate`` / ``WR_pw_list_devices``、
       ``WR_pw_grant_permissions`` / ``WR_pw_clear_permissions``、
       ``WR_pw_clock_install`` / ``_set_time`` / ``_run_for``
     - Selenium 的走 Chromium DevTools 與 WebRunner 自己的裝置預設；權限名稱
       沿用 Playwright 的。``WR_clock_freeze`` 修補 ``Date`` 與
       ``performance.now``；Playwright 的時鐘還控制計時器。
   * - 點擊、懸停
     - ``WR_element_click``；``WR_left_click`` / ``WR_move_to_element``
       再 ``WR_perform``
     - ``WR_pw_element_click`` / ``WR_pw_element_hover``，或帶 selector 的
       ``WR_pw_click`` / ``WR_pw_hover``
     - Selenium 的 ActionChains 指令會排隊到 ``WR_perform`` 才執行；
       Playwright 立即執行。
   * - 輸入
     - ``WR_element_input``
     - ``WR_pw_element_type_text``、``WR_pw_element_fill``
     - ``WR_element_input`` 與 ``type_text`` 會接在欄位既有文字之後輸入；``fill``
       會取代原本的值。
   * - 選擇選項
     - ``WR_element_select_by_value`` / ``_by_index`` / ``_by_visible_text``
     - ``WR_pw_select_option``、``WR_pw_element_select_option``
     - 兩個 Playwright 指令都收值，或用關鍵字 ``index`` / ``label`` 指定；
       ``WR_pw_select_option`` 先收 selector。在 ``<select multiple>`` 中，
       Selenium 會加選，Playwright 則取代原本的選擇，除非 ``keep_selected`` 為 true。
   * - 等待
     - ``WR_implicitly_wait``、``WR_wait_for_element`` （``present`` /
       ``visible`` / ``clickable`` / ``hidden``）、``WR_wait_for_url``、
       ``WR_wait_for_title``、``WR_wait_for_ready_state``
     - ``WR_pw_wait_for_selector`` / ``_url`` / ``_load_state`` /
       ``_timeout``、``WR_pw_wait_for_title``
     - Playwright 在每個動作前還會自動等元素可操作。Selenium 的等待逾時用秒。
       ``WR_wait_for_element`` 會把元素設為目前元素，除非 ``make_current`` 為 false；
       ``WR_pw_wait_for_selector`` 則要設為 true 才會。逾時設為 0 時，Selenium
       只檢查一次，Playwright 則無限等待。
   * - 逾時
     - ``WR_set_page_load_timeout``、``WR_set_script_timeout``
     - ``WR_pw_set_default_timeout``、
       ``WR_pw_set_default_navigation_timeout``
     - Selenium 用秒，Playwright 用毫秒。
   * - JavaScript
     - ``WR_execute_script``、``WR_execute_async_script``
     - ``WR_pw_evaluate``
     - ``WR_set_allow_arbitrary_script(False)`` 會同時關閉兩者。
   * - 截圖
     - ``WR_save_screenshot``、``WR_save_full_page_screenshot``、
       ``WR_get_screenshot_as_png``、``WR_get_screenshot_as_base64``
     - ``WR_pw_screenshot`` （``full_page``）、``WR_pw_screenshot_bytes``、
       ``WR_pw_screenshot_base64``
     - 兩邊的形式相同。
   * - PDF
     - ``WR_print_page``
     - ``WR_pw_print_page``
     - Playwright 只能從 headless Chromium 列印。
   * - Cookie
     - ``WR_get_cookies``、``WR_get_cookie``、``WR_add_cookie``、
       ``WR_delete_cookie``、``WR_delete_all_cookies``、``WR_save_cookies``、
       ``WR_load_cookies``
     - ``WR_pw_get_cookies``、``WR_pw_get_cookie``、``WR_pw_add_cookies``
       （清單）、``WR_pw_delete_cookie``、``WR_pw_clear_cookies``、
       ``WR_pw_save_cookies``、``WR_pw_load_cookies``、
       ``WR_pw_save_storage_state`` （用 context 選項 ``storage_state`` 載回）
     - Selenium 的指令只處理目前頁面的 cookie，加上 ``all_sites`` 則處理所有網站
       （僅 Chromium）。Playwright 的指令處理整個 context，加上
       ``current_page_only`` 則只處理目前頁面。兩個後端可以讀取彼此的 cookie 檔。
       Storage state 同時包含 cookie 與 localStorage。
   * - Submit、CSS 值、屬性
     - ``WR_element_submit``、``WR_element_value_of_css_property``、
       ``WR_element_get_dom_attribute``、``WR_element_get_attribute``
     - ``WR_pw_element_submit``、``WR_pw_element_value_of_css_property``、
       ``WR_pw_element_get_attribute``
     - Playwright 的 ``get_attribute`` 讀 DOM 屬性。加上 ``or_property`` 時，結果和
       ``WR_element_get_attribute`` 相同：先讀 property，也就是連結的完整網址或輸入的值。
       ``WR_pw_element_submit`` 用表單的 ``requestSubmit``，所以會觸發 submit
       事件與驗證。
   * - 斷言
     - ``WR_check_current_webdriver``、``WR_element_assert``
     - ``WR_pw_check_current_page`` （``title``、``url`` / ``current_url``、
       ``viewport_size``、``page_count``）、``WR_pw_element_assert`` （``tag_name``、
       ``text``、``value``、``visible``、``enabled``、``checked``、``size``、
       ``location``）
     - 兩邊的斷言都會拋出例外，不符時該動作就失敗。Selenium 的斷言另外把
       不符記進測試紀錄；``WR_set_raise_wrapper_errors`` 設為 ``false``
       可回到舊行為，讓動作仍算成功。
   * - 分頁
     - ``WR_new_window``、``WR_switch``、``WR_switch_to_window_by_url``、
       ``WR_switch_to_window_by_title``、``WR_close_window``
     - ``WR_pw_new_page``、``WR_pw_switch_to_page`` （依索引）、
       ``WR_pw_switch_to_page_by_url``、``WR_pw_switch_to_page_by_title``、
       ``WR_pw_close_page``、``WR_pw_page_count``、``WR_pw_bring_to_front``
     - 兩邊的 URL 與標題都比對大小寫敏感的子字串；Playwright 還會追蹤網站自己
       開的分頁。
   * - 捲動、依偏移拖曳
     - ``WR_scroll``、``WR_scroll_to_top``、``WR_scroll_to_bottom``、
       ``WR_drag_and_drop_offset``
     - ``WR_pw_scroll``、``WR_pw_scroll_to_top``、``WR_pw_scroll_to_bottom``、
       ``WR_pw_drag_and_drop_offset``
     - Playwright 的拖曳收 selector；Selenium 的拖曳傳給它的元素。
   * - 啟動單一瀏覽器
     - ``WR_set_driver``
     - ``WR_pw_launch``
     - 下載 driver 與 BiDi 的引數在 Playwright 沒有對應，也不需要。
   * - 標題斷言、重新載入
     - ``WR_assert_title``、``WR_reload`` （``ignore_cache``）
     - ``WR_pw_check_current_page`` （``title``）、``WR_pw_refresh``
     - 略過快取的重新載入兩邊都走 DevTools（``Page.reload``），所以只支援
       Chromium。
   * - 鍵盤
     - ``WR_press_keys``；``WR_send_keys``、``WR_press_key``、
       ``WR_release_key`` 之後接 ``WR_perform``
     - ``WR_pw_keyboard_press`` / ``_type`` / ``_down`` / ``_up``
     - 按鍵名稱不同（``ENTER`` 與 ``Enter``）。按住 Shift 時 Selenium 會輸入
       大寫，Playwright 不會。
   * - 在游標位置操作滑鼠、鏈中的暫停
     - ``WR_left_click``、``WR_right_click``、``WR_left_double_click``、
       ``WR_left_click_and_hold``、``WR_release`` （不帶元素）、
       ``WR_pause``，之後接 ``WR_perform``
     - ``WR_pw_mouse_down`` / ``WR_pw_mouse_up``、``WR_pw_wait_for_timeout``
     - Selenium 的也可以帶已記錄的 ``TestObject`` 名稱；Playwright 的作用在
       游標所在位置。Selenium 用秒，Playwright 用毫秒。
   * - Origin 的 storage
     - ``WR_clear_origin_storage``
     - ``WR_pw_cdp`` （``Storage.clearDataForOrigin``）
     - 兩邊都只支援 Chromium。
   * - 讀取頁面的指令（稽核、擷取、預算、模擬……）
     - 以函式庫命名，例如 ``WR_sri_verify_page``、
       ``WR_inp_tracker_install``、``WR_geo_locale_apply``、
       ``WR_touch_gesture_dispatch``
     - 同一批指令
     - 它們作用在目前開著的瀏覽器上（見下方「兩個後端都能使用的指令」）。
   * - Init script、封鎖 URL
     - ``WR_add_script_to_evaluate_on_new_document``、``WR_block_urls`` /
       ``WR_unblock_urls`` （CDP）
     - ``WR_pw_add_init_script``、``WR_pw_block_urls`` / ``WR_pw_unblock_urls``
     - Selenium 的只支援 Chromium。兩邊的 pattern 都以 ``*`` 代表任意字元。
       Playwright 的兩者都會帶到重建的 context；兩個 init script 指令都受
       任意腳本閘門管制。
   * - Frame
     - ``WR_switch``、``WR_iframe_switch_chain``、
       ``WR_iframe_back_to_default``
     - ``WR_pw_switch_to_frame`` （一個 selector，或巢狀 iframe 的一串 selector）、
       ``WR_pw_switch_to_parent_frame``、``WR_pw_switch_to_main_frame``
     - 兩邊的模型相同：切換後 selector 指令都作用在選定的 frame，直到切回來；
       Playwright 在導覽或切換分頁時也會回到頁面。滑鼠、鍵盤與截圖一律作用在
       頁面上。
   * - 裝置模擬
     - ``WR_set_device_metrics`` + ``WR_set_user_agent``
     - ``WR_pw_emulate``、``WR_pw_list_devices``
     - Selenium 的做法只支援 Chromium（CDP），也沒有具名裝置。
   * - 地理位置、時區、語系
     - ``WR_set_geolocation``、``WR_set_timezone``、``WR_set_locale``
     - ``WR_pw_set_geolocation``、``WR_pw_set_timezone``、
       ``WR_pw_set_locale``
     - ``WR_pw_clear_geolocation`` 清除覆寫（Selenium：
       ``WR_clear_geolocation_override``）。Selenium 的只支援 Chromium（CDP）。``WR_pw_set_timezone`` 與
       ``WR_pw_set_locale`` 會重建 Playwright context：cookie、localStorage
       與目前分頁的網址會帶過去，其他開著的分頁會關閉。
   * - User agent、額外 header、其他 context 選項
     - ``WR_set_user_agent``、``WR_set_extra_http_headers`` （CDP）
     - ``WR_pw_set_user_agent``、``WR_pw_set_extra_http_headers``、
       ``WR_pw_set_context_options`` （任何 ``browser.new_context`` 選項）、
       帶 ``context_options`` 的 ``WR_pw_launch``
     - Selenium 的只支援 Chromium。Playwright 維持一份合併後的 context
       選項，所以每個設定都不會蓋掉其他設定。額外 header 在 Selenium 會取代
       先前的，除非 ``merge`` 為 true；在 Playwright 則會加上去，除非 ``replace`` 為 true。
   * - 下載、快取
     - ``WR_set_download_directory`` + ``WR_wait_for_download``、
       ``WR_set_cache_disabled`` （CDP）
     - ``WR_pw_download(selector, save_to)`` （點擊並儲存一步完成）、
       ``WR_pw_set_cache_disabled``
     - Playwright 的快取開關各瀏覽器都能用：只要有 route 生效，HTTP 快取就會
       關閉。
   * - 視覺回歸、錄製器、callback
     - ``WR_visual_capture_baseline``、``WR_visual_compare``、
       ``WR_recorder_start`` / ``_stop`` / ``_pull_events`` / ``_save``；
       callback executor
     - ``WR_pw_visual_capture_baseline``、``WR_pw_visual_compare``、
       ``WR_pw_recorder_start`` / ``_stop`` / ``_pull_events`` / ``_save``；
       每個 ``WR_pw_*`` 指令也都能當 callback 的觸發指令
     - 行為相同：同一套比對與錄製腳本在 Playwright 頁面上執行。
   * - Console、JavaScript 錯誤、回應、DOM 變動
     - ``WR_event_capture_start`` （``dom_mutations=True`` 收 DOM 變動）、
       ``WR_event_capture_stop`` / ``_clear``、``WR_console_messages``、
       ``WR_network_responses``、``WR_dom_mutations``、
       ``WR_assert_no_console_errors``、``WR_assert_no_5xx``、
       ``WR_assert_no_4xx_or_5xx`` （BiDi）
     - ``WR_pw_event_capture_start`` / ``_stop`` / ``_clear``、
       ``WR_pw_console_messages``、``WR_pw_network_responses``、
       ``WR_pw_assert_no_console_errors``、``WR_pw_assert_no_5xx``、
       ``WR_pw_assert_no_4xx_or_5xx``
     - Selenium 的需要以 ``enable_bidi=True`` 啟動的 driver，Chrome 與 Firefox
       都能用。JavaScript 錯誤以 ``error`` 記在 console 清單裡。DOM 變動只有
       Selenium 有。
   * - HAR
     - ``WR_start_har_recording``、``WR_stop_har_recording(har_path)`` （BiDi）
     - ``WR_pw_start_har_recording(har_path)``、``WR_pw_stop_har_recording``
     - Selenium 的 HAR 有 header、狀態碼與耗時，沒有內容（BiDi 事件不帶
       body）；Playwright 的可以內嵌內容。
   * - 回應模擬
     - ``WR_route_mock``、``WR_route_mock_json``、``WR_route_unmock``、
       ``WR_route_clear`` （BiDi）
     - ``WR_pw_route_mock``、``WR_pw_route_mock_json``、``WR_pw_route_unmock``、
       ``WR_pw_route_clear``
     - Selenium 接受完整 URL、``*/path`` 或 ``**/path`` （任何主機上的這個
       路徑），或 URL 各部分的 dict（``hostname``、``pathname`` …）；
       Playwright 接受任何 glob。在 Selenium 上模擬頁面本身的文件會卡住載入它
       的導覽，所以只模擬頁面去抓的資源。
   * - 網路節流、原始 CDP
     - ``WR_throttle``、``WR_set_network_conditions``、
       ``WR_execute_cdp_cmd``、``WR_cdp``
     - ``WR_pw_throttle``、``WR_pw_cdp``
     - 兩邊都只支援 Chromium。
   * - Storage、service worker、shadow DOM、上傳、自我修復、axe、效能
     - ``WR_local_storage_*``、``WR_session_storage_*``、``WR_sw_*``、
       ``WR_shadow_query``、``WR_upload_file``、``WR_find_with_healing``、
       ``WR_a11y_run_audit``、``WR_perf_collect``
     - 同名加上 ``WR_pw_`` 前綴（``WR_pw_shadow_query``、
       ``WR_pw_a11y_run_audit`` …）
     - 行為相同。

只有 Selenium 有
----------------

* Internet Explorer 與真正的 Safari。Playwright 的 WebKit 不是 Safari。
* Selenium Grid（``WR_start_remote_driver``）
* Appium 工作階段（``WR_appium_*``）
* 視窗的位置與大小（``WR_maximize_window``、``WR_minimize_window``、``WR_fullscreen_window``、``WR_set_window_position``、``WR_set_window_rect``）。Playwright 設定的是頁面大小，
  使用 ``WR_pw_set_viewport_size``。

只有 Playwright 有
------------------

* WebKit
* Trace 與錄影（``WR_pw_tracing_start`` / ``WR_pw_tracing_stop``、``WR_pw_video_start`` / ``WR_pw_video_stop``）
* 以使用者的角度尋找元素的 ``WR_pw_find_by``：依 ``role``、``text``、``label``、``placeholder``、``alt_text``、``title`` 或 ``test_id``

兩個後端都能使用的指令
----------------------

讀取或改變頁面的函式庫指令，例如稽核、預算與模擬，會使用目前開啟的瀏覽器。兩者都開啟時使用 Selenium；以 ``--backend playwright`` 執行時則使用 Playwright。

少數指令需要 Selenium，只開啟 Playwright 頁面時會明確說明：``WR_multi_tab_*``、``WR_bidi_backend_subscribe``、``WR_cdp_tap_start``、``WR_console_error_budget_page``、
``WR_dismiss_cookie_consent``，以及操作瀏覽器視窗的 ``WR_ac_*`` 指令。

在 Playwright 上，這類指令中的 ``set_window_size`` 設定的是頁面大小，非同步指令碼也沒有 30 秒的限制。使用 DevTools 的指令在兩個後端上都需要 Chromium。

Selenium Grid
-------------

.. code-block:: json

    [
      ["WR_start_remote_driver", {"hub_url": "http://grid.example:4444", "capabilities": {"browserName": "chrome"}}],
      ["WR_to_url", {"url": "https://example.com"}],
      ["WR_quit_all"]
    ]

這個瀏覽器會成為目前的瀏覽器，其他 ``WR_*`` 指令都會使用它。``docker/docker-compose.yml`` 會啟動一個可供試用的 Grid（:doc:`../ci/ci_doc`）。

以 Appium 操作手機與平板
------------------------

安裝 ``Appium-Python-Client`` 並啟動 Appium 伺服器。``WR_appium_start`` 接受伺服器位址與 capabilities：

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

``WR_appium_android_caps`` 與 ``WR_appium_ios_caps`` 可產生 capabilities。``je_web_runner.utils`` 的 ``appium_integration.gestures`` 提供 ``swipe``、``scroll``、``long_press``、``pinch`` 與
``double_tap``。
