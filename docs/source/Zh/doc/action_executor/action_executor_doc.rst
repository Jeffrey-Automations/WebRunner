動作檔
======

動作檔是一份指令清單，執行器依序執行。本頁說明格式、變數、流程控制、重複使用，以及失敗時的處理。

所有指令與引數都列在儲存庫的 ``docs/reference/command_reference.md``，也可以用 ``webrunner --list-commands`` 查看。

.. contents:: 本頁內容
   :local:
   :depth: 1

動作
----

動作是一個清單：指令名稱，接著是引數。

.. code-block:: python

    ["command"]                              # 沒有引數
    ["command", {"key": "value"}]            # 關鍵字引數
    ["command", [arg1, arg2]]                # 位置引數
    ["command", [arg1], {"key": "value"}]    # 兩者並用

檔案的內容是動作清單，或是一個物件：動作放在 ``webdriver_wrapper``，設定放在 ``meta`` （見 `檔案設定`_）。兩者都是 JSON。

.. code-block:: json

    [
      ["WR_new_driver", {"webdriver_name": "chrome"}],
      ["WR_to_url", {"url": "https://example.com"}],
      ["WR_find_element_by", {"selector": "a"}],
      ["WR_element_click"],
      ["WR_quit_all"]
    ]

用 ``webrunner --lint FILE`` 可以只檢查檔案而不執行。它會找出未知的指令、拼錯或缺少的引數、舊名稱等問題。

執行動作
--------

在命令列以 ``webrunner -e FILE`` 執行一個檔案，以 ``webrunner -d DIR`` 執行整個目錄（:doc:`../cli/cli_doc`）。在 Python 中：

.. code-block:: python

    from je_web_runner import execute_action, execute_files, execute_one

    results = execute_action([["WR_to_url", {"url": "https://example.com"}], ["WR_get_title"]])
    url = execute_one(["WR_get_current_url"])
    execute_files(["login.json", "checkout.json"])

* ``execute_action`` 執行一份清單，回傳從 ``"execute: <action>"`` 對應到結果的 dict。重複的動作會在鍵後加上 ``#2``、``#3``，
  以此類推。失敗的動作會記下錯誤，並繼續執行下一個。
* ``execute_one`` 執行一個動作並回傳結果。動作失敗時拋出 ``WebRunnerExecuteException``，原始錯誤為其原因。它不會印出任何內容。
* ``execute_files`` 執行多個檔案，以清單回傳各檔案的結果。

最常用的指令
------------

.. list-table::
   :header-rows: 1
   :widths: 22 78

   * - 工作
     - 指令
   * - 瀏覽器
     - ``WR_new_driver``、``WR_change_index_of_webdriver``、``WR_attach_to_existing_browser``、``WR_quit_current``、
       ``WR_quit_all``
   * - 導覽
     - ``WR_to_url``、``WR_back``、``WR_forward``、``WR_refresh``、``WR_get_current_url``、``WR_get_title``
   * - 尋找
     - ``WR_find_element_by`` （``selector``、``by``）、``WR_find_elements_by``、``WR_find_recorded_element``
   * - 等待
     - ``WR_wait_for_element`` （``state``：``present``、``visible``、``clickable``、``hidden``）、``WR_wait_for_url``、
       ``WR_wait_for_title``、``WR_wait_for_ready_state``、``WR_sleep``
   * - 操作目前元素
     - ``WR_element_click``、``WR_element_input``、``WR_element_clear``、``WR_element_check``、
       ``WR_element_uncheck``、``WR_element_hover``、``WR_element_select_by_value``、
       ``WR_element_select_by_visible_text``、``WR_element_submit``
   * - 讀取目前元素
     - ``WR_element_inner_text``、``WR_element_get_attribute``、``WR_element_is_displayed``
   * - 鍵盤與滑鼠
     - ``WR_press_keys``；``WR_left_click``、``WR_drag_and_drop`` 等排入佇列的滑鼠指令，最後執行 ``WR_perform``
   * - 檢查
     - ``WR_assert_title``、``WR_element_assert``、``WR_check_current_webdriver``、``WR_assert_var``
   * - 視窗、框架、對話框
     - ``WR_new_window``、``WR_switch_to_window_by_url``、``WR_close_window``、``WR_iframe_switch_chain``、
       ``WR_switch``、``WR_alert_accept``、``WR_alert_dismiss``
   * - 截圖與 PDF
     - ``WR_save_screenshot``、``WR_save_full_page_screenshot``、``WR_print_page``
   * - Cookie
     - ``WR_get_cookies``、``WR_add_cookie``、``WR_save_cookies``、``WR_load_cookies``、``WR_delete_all_cookies``
   * - 檔案
     - ``WR_upload_file``、``WR_set_download_directory``、``WR_wait_for_download``
   * - JavaScript
     - ``WR_execute_script``、``WR_execute_async_script``
   * - HTTP
     - ``WR_http_get``、``WR_http_post``、``WR_http_assert_status``、``WR_http_assert_json_contains``
   * - 報告
     - ``WR_set_record_enable``、``WR_generate_all_reports``

Playwright 指令以 ``WR_pw_`` 開頭，:doc:`../backends/backends_doc` 列出兩者的對照。

``WR_sleep`` 等待固定的秒數。請優先使用等待指令：頁面就緒時立刻返回，沒有就緒時則以清楚的訊息失敗。

執行器也註冊了無害的 Python 內建函式，例如 ``print``、``len`` 與 ``sorted``。``eval``、``exec`` 與 ``open`` 不可使用。

``WR_get_webdriver_manager``、``WR_SaveTestObject``、``WR_quit`` 等舊名稱仍然有效，``webrunner --migrate PATH`` 會把它們改成新名稱。

變數
----

動作可以保存一個值，供後面的動作使用。執行器在呼叫指令前，才替換動作引數中的 ``${name}``。

.. code-block:: python

    [
        ["WR_set_var", {"name": "base", "value": "${ENV.BASE_URL}"}],
        ["WR_to_url", {"url": "${base}/login"}],
        ["WR_capture", {"name": "title", "action": ["WR_get_title"]}],
        ["WR_assert_title", {"value": "${title}"}],
    ]

* ``WR_set_var`` （``name``、``value``）保存一個值。``WR_capture`` （``name``、``action``）執行一個動作並保存它的回傳值；該動作失敗時，
  ``WR_capture`` 也失敗，變數維持原狀。``WR_get_var`` （``name``、``default``）、``WR_unset_var``、``WR_clear_vars`` 與
  ``WR_list_vars`` （只列名稱）用來讀取和移除變數。
* ``${name}`` 讀取變數，``${name.key.0}`` 讀取 dict 的鍵或清單的索引，``${ENV.KEY}`` 讀取環境變數。變數不可命名為 ``ENV`` 或
  ``ROW``。
* 引數恰好是一個佔位符時，會得到保留型別的值；位於較長的字串中時，以文字插入。
* 找不到對應名稱的佔位符會原樣保留，因此資料集的 ``${ROW.col}`` 和指令碼引數中的 JavaScript 樣板字串都能正常使用。變數存在但路徑不存在時，
  動作會失敗。
* 指令名稱不會被替換，所以變數無法選用閘門拒絕的指令。動作的紀錄顯示原始寫法，不是展開後的值；Selenium 包裝器呼叫所記錄的則是展開後的值。
* ``WR_execute_action``、``WR_run_with_dataset`` 與 ``WR_capture`` 內含稍後才執行的動作，其中的佔位符在各動作執行時才展開。
* 變數屬於執行器（``executor.variables``，型別為 ``je_web_runner.utils.flow.VariableStore``），直到 ``WR_clear_vars`` 為止。執行目錄時，
  後面的檔案看得到前面檔案的變數；``--parallel-mode process`` 讓每個工作行程有自己的變數，非同步執行器則給每份清單一份副本
  （``Executor.isolated_variables``），清單結束即消失。

流程控制
--------

區塊決定執行哪些動作。區塊內是一般的動作，因此可以巢狀使用。

.. code-block:: python

    [
        ["WR_for_each", {"items": ["/", "/pricing", "/docs"], "var": "path", "do": [
            ["WR_to_url", {"url": "${base}${path}"}],
            ["WR_if", {
                "condition": {"succeeds": ["WR_wait_for_element", {"selector": "#cookie-banner", "timeout": 2}]},
                "then": [["WR_dismiss_cookie_consent"]],
            }],
        ]}],
        ["WR_try", {
            "do": [["WR_retry_block", {"retries": 2, "backoff": 1, "do": [
                ["WR_refresh"],
                ["WR_wait_for_title", {"pattern": "Dashboard", "timeout": 5}],
            ]}]],
            "on_error": [["WR_save_screenshot", {"file_path": "dashboard_never_loaded.png"}], ["WR_fail", {"message": "${error}"}]],
            "always": [["WR_quit_all"]],
        }],
    ]

* ``WR_if`` （``condition``、``then``、``otherwise``）在條件成立時執行 ``then``，否則執行 ``otherwise``。
* ``WR_for_each`` （``items``、``do``、``var``、``index_var``）對清單（或保存清單的 ``${name}``）的每個元素執行一次 ``do``。元素放在變數
  ``var`` （預設 ``item``），從 0 起算的位置放在 ``index_var``；兩者在迴圈結束時消失。
* ``WR_repeat`` （``times``、``do``、``index_var``）執行 ``do`` 固定的次數。
* ``WR_while`` （``condition``、``do``、``max_iterations``）在條件成立期間重複執行 ``do``。``max_iterations`` 為必填；達到次數後條件仍成立時，
  迴圈會失敗。
* ``WR_try`` （``do``、``on_error``、``always``）：有 ``on_error`` 時，``do`` 失敗會執行它，失敗訊息在 ``${error}``，且整個動作算通過；
  沒有時，失敗仍是失敗。``always`` 一定會執行。
* ``WR_retry_block`` （``do``、``retries``、``backoff``）在其中一個動作失敗時，重新執行整個區塊，最多再試 ``retries`` 次。
* ``WR_fail`` （``message``）直接失敗。``WR_assert_var`` （``var``、``op``、``value``）在變數不符合運算子時失敗。

條件是一個 JSON 物件，絕不是程式碼：

* ``{"var": "name.path", "op": "eq", "value": 1}`` 比較變數，``value`` 中的佔位符會展開。運算子有 ``eq``、``ne``、``gt``、``ge``、``lt``、
  ``le``、``contains``、``in``、``startswith``、``endswith``、``exists``、``truthy`` （預設）與 ``falsy``。未設定的變數對 ``exists`` 與 ``truthy`` 為假，
  對 ``falsy`` 為真，用於比較則是錯誤。
* ``{"succeeds": [action]}`` 執行一個動作，沒有失敗即為真。
* ``{"all": [...]}``、``{"any": [...]}`` 與 ``{"not": ...}`` 組合條件；``all`` 與 ``any`` 在能決定結果時就停止。
* 單純的值（``true``、``"${flag}"``）展開後就是它自己。

第一個失敗的動作會中止所在的區塊，並讓包含該區塊的動作失敗，而且只記錄一次。清單刻意處理的失敗（``succeeds`` 條件中的動作、有 ``on_error``
的 ``WR_try``、``WR_retry_block`` 或重試設定會重做的嘗試）不算執行失敗：在測試紀錄中，錯誤文字移到 ``handled_exception``，而 ``program_exception`` 為
``"None"``，所以報告與 ``--rerun-failed`` 不會計入。巢狀動作與最上層動作經過相同的閘門（拒絕的指令、指令碼閘門、MCP 政策）與重試設定，佔位符也在執行時
才展開，因此迴圈的每一輪都能看到當時的值。

呼叫另一個動作檔
----------------

``WR_call_file`` （``path``、``params``）就地執行另一個動作檔的動作，共用的流程只需要寫一次。

.. code-block:: python

    # flows/login.json
    [
        ["WR_to_url", {"url": "${base}/login"}],
        ["WR_find_element_by", {"selector": "#user"}],
        ["WR_element_input", {"input_value": "${user}"}],
    ]

    # flows/checkout.json
    [
        ["WR_call_file", {"path": "login.json", "params": {"base": "${ENV.BASE_URL}", "user": "alice"}}],
        ["WR_to_url", {"url": "${ENV.BASE_URL}/cart"}],
    ]

* ``params`` 會成為被呼叫檔案的變數，呼叫結束即消失。呼叫者的其他變數也看得到。
* 相對的 ``path`` 從發出呼叫的檔案所在目錄算起。``execute_files``、``Executor.execute_file`` 與命令列（``-e``、``-d``）會設定該檔案；
  ``--execute_str``、``execute_action``、socket 伺服器與 MCP 工具沒有檔案，使用工作目錄。``--parallel-mode async`` 會把各清單的檔案傳給非同步
  執行器。
* 被呼叫的檔案必須在工作目錄之下，或在本次執行起始檔案的目錄之下；``..`` 無法到達其他位置。正在執行的檔案不能再次被呼叫，呼叫最多巢狀 20 層。
* 第一個失敗的動作會中止被呼叫的檔案，並讓 ``WR_call_file`` 失敗。``WR_execute_files`` 是較舊的指令：不接受參數、從工作目錄解析路徑，
  且只記錄失敗而不讓自己失敗。

共用定位器
----------

定位器檔把專案的元素集中命名，頁面改變時只需要修改一處：

.. code-block:: json

    {
      "login_button": {"by": "css selector", "value": "#login"},
      "user_field": {"by": "id", "value": "user"}
    }

.. code-block:: json

    [
      ["WR_load_locators", {"path": "locators.json"}],
      ["WR_find_recorded_element", {"element_name": "user_field"}],
      ["WR_element_input", {"input_value": "alice"}],
      ["WR_find_recorded_element", {"element_name": "login_button"}],
      ["WR_element_click"]
    ]

* ``by`` 是 Selenium 的策略：``css selector`` （預設）、``id``、``name``、``xpath``、``class name``、``tag name``、``link text`` 或
  ``partial link text``。
* ``path`` 相對於動作檔。``--locators FILE`` 或專案設定中的 ``locators = ["locators.json"]`` 會為整次執行載入檔案。
* ``WR_save_locator`` （``name``、``value``、``by``）保存單一定位器。
* 兩個後端中使用已存名稱的指令都接受這個名稱：``WR_find_recorded_element`` 與
  ``WR_pw_find_element_with_test_object_record``。

檔案設定
--------

物件形式的檔案把動作放在 ``webdriver_wrapper``，把執行設定放在 ``meta``。``tags`` 與 ``depends_on`` 由命令列挑選檔案時讀取，其餘由執行器讀取。

.. code-block:: json

    {
      "meta": {
        "tags": ["checkout"],
        "vars": {"base": "${ENV.BASE_URL}", "user": "alice"},
        "setup": [["WR_new_driver", {"webdriver_name": "chrome"}]],
        "teardown": [["WR_quit_all"]],
        "retries": 1,
        "fail_fast": true
      },
      "webdriver_wrapper": [
        ["WR_call_file", {"path": "login.json", "params": {"user": "${user}"}}],
        ["WR_to_url", {"url": "${base}/cart"}]
      ]
    }

* ``setup``：在檔案本身的動作之前執行。
* ``teardown``：在最後執行，即使前面的動作失敗或啟用了 fail-fast 也會執行。
* ``vars``：預設變數。同名變數不存在時才會設定，值中的佔位符會展開。由 ``WR_call_file`` 執行的檔案，用它補上 ``params`` 沒有提供的名稱，呼叫結束即消失。
* ``skip``：文字形式的原因。檔案的動作、``setup`` 與 ``teardown`` 都不執行，改為記錄一個內容為 ``skipped: <reason>`` 的 ``WR_note`` 動作。只寫 ``true``
  而沒有原因是錯誤。
* ``retries`` （0 到 100）與 ``retry_backoff`` （秒）：此檔案動作的重試設定，結束後恢復先前的設定。
* ``fail_fast``：此檔案使用 ``true`` 或 ``false``，不論執行器的設定為何。
* ``dataset``：``.csv`` 或 ``.json`` 檔（相對路徑從動作檔算起，且必須在工作目錄或本次執行起始檔案的目錄之下），或直接寫成物件清單的資料列。檔案本身的
  動作會對每一列執行一次。每一列之前會插入一個 ``WR_use_row`` 動作，讓該列可用 ``${ROW.column}`` 讀取，從 0 起算的位置在 ``${ROW_INDEX}``；``setup`` 與
  ``teardown`` 只在所有列的前後各執行一次。讀取不存在的欄位是錯誤。CSV 的值是文字，JSON 的值保留型別。命令列的 ``--dataset FILE`` 會套用到所有沒有
  ``meta.dataset`` 的檔案；由 ``WR_call_file`` 執行的檔案只使用自己的。

``meta`` 的內容格式不正確時，會在執行任何動作之前拋出 ``FlowError``。

Fail-fast
---------

預設情況下，失敗的動作會被記錄，並繼續執行下一個。``executor.set_fail_fast(True)``、動作 ``["WR_set_fail_fast"]`` （從下一份清單起生效）或
``meta.fail_fast`` 可以改變這個行為：清單中第一個動作失敗後，其餘動作記為
``skipped: an earlier action of this list failed (fail-fast)`` 而不執行，但 ``teardown`` 除外。被跳過的動作在命令列的結束代碼中算作失敗。

它作用於清單或檔案的動作。單獨的 ``execute_one`` 不會被跳過；在動作內執行的清單（``WR_execute_action``）屬於該動作；由 ``WR_try`` 處理的失敗不會觸發它。
非同步執行器則對每份清單分別套用。

單次執行的狀態（獨立清單的變數、執行中的檔案、fail-fast、檔案的 ``meta.retries``、追蹤中的紀錄）以 ``contextvars`` 分開保存：``--parallel`` 的每個執行緒和
``--parallel-mode async`` 的每份清單都有自己的狀態，非同步執行器為同步指令啟動的執行緒則看得到啟動它的清單的狀態。

重試與失敗證據
--------------

.. code-block:: python

    from je_web_runner.utils.executor.action_executor import executor

    executor.set_retry_policy(retries=2, backoff=0.5)
    executor.set_failure_screenshot_dir("failures")
    executor.set_failure_bundle_dir("bundles")

* 重試設定會重做失敗的動作，最多 ``retries`` 次。每次等待的時間逐漸加長：先是 ``backoff`` 秒，再來是兩倍，以此類推。
* 截圖目錄會為每個失敗的動作存一張 PNG；Playwright 正在錄製 trace 時，也會存下 trace。
* 失敗包目錄會為每個失敗的動作存一個 zip，內含動作、錯誤、截圖與頁面的 HTML。

專案設定中的 ``retries``、``retry_backoff``、``failure_screenshot_dir`` 與 ``failure_bundle_dir`` 對命令列執行有相同的作用。

``WR_to_url`` 或 ``WR_element_assert`` 之類的 Selenium 呼叫失敗時，動作也會失敗。``executor.set_raise_wrapper_errors(False)``，或在檔案開頭加上
``["WR_set_raise_wrapper_errors", [false]]``，可恢復舊行為：只記錄錯誤，動作仍算通過。

執行不受信任的檔案
------------------

.. code-block:: python

    executor.set_allow_arbitrary_script(False)
    executor.allow_packages("my_helpers")

* 關閉指令碼閘門後，執行 JavaScript 或原始 CDP 的指令會被拒絕：``WR_execute_script``、``WR_execute_async_script``、``WR_pw_evaluate``、``WR_cdp``、
  ``WR_pw_cdp`` 與加入初始指令碼的指令。閘門預設為開啟。
* ``WR_add_package_to_executor`` 會拒絕所有未列在 ``allow_packages`` 的套件。這是預設行為，因為能載入 ``os`` 的檔案就能執行任何東西。動作檔無法改變這項設定。

請見 :doc:`../package_manager/package_manager_doc`。

自訂指令
--------

.. code-block:: python

    from je_web_runner import add_command_to_executor, execute_action

    def greet(name: str) -> str:
        return f"hello {name}"

    add_command_to_executor({"greet": greet})
    execute_action([["greet", {"name": "alice"}]])

只接受函式與方法，其他物件會拋出 ``WebRunnerAddCommandException``。要在多個專案間共用指令，請發佈成指令外掛
（:doc:`../package_manager/package_manager_doc`）。

函式庫指令
----------

``je_web_runner/utils`` 下的輔助函式庫都能在動作檔中使用。為 Python 設計的函式庫有名為 ``WR_<library>_<verb>`` 的對應指令；它們接收並回傳 JSON 值，因此結果
可用於 ``WR_capture``、``WR_if`` 與 ``WR_assert_var``。

.. code-block:: python

    [
        ["WR_to_url", {"url": "${base}/checkout"}],
        ["WR_sri_verify_assert_all_ok"],                                   # 讀取目前頁面
        ["WR_capture", {"name": "leaks", "action": ["WR_token_leak_detector_scan_page"]}],
        ["WR_assert_var", {"var": "leaks", "op": "eq", "value": []}],
        ["WR_wcag22_touch_target_audit_page"],
        ["WR_download_verify_assert", {"path": "downloads/invoice.pdf", "checks": {"min_size_bytes": 1024}}],
    ]

* 這些指令位於 ``je_web_runner/utils/executor/_commands_<theme>.py``，由 ``_adapter_commands.py`` 合併。每個指令在被呼叫時才匯入函式庫，所以匯入
  ``je_web_runner`` 不會載入它們。
* 函式庫的指令通常有三種：依引數傳入的資料回傳檢查結果；讀取目前瀏覽器的頁面（名稱含 ``_page``，或省略資料引數時）；以及名稱含 ``assert``、檢查失敗時拋出該
  函式庫例外的指令。讀取頁面的指令只執行固定的指令碼。
* ``_adapter_commands.PYTHON_ONLY`` 列出沒有指令的套件與原因：它們需要呼叫者提供 Python 函式或物件，或屬於引擎的一部分。套件既沒有指令也沒有原因時，
  ``test/unit_test/test_adapter_commands.py`` 會失敗。
* MCP 的執行工具會拒絕 ``_adapter_commands.NETWORK_COMMANDS`` （連線到引數指定主機的指令）與 ``PROCESS_COMMANDS`` （啟動本機行程的指令），除非設定
  ``WEBRUNNER_MCP_ALLOW_UNSAFE_COMMANDS=1``。
