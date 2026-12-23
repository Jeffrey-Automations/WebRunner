錄製器、編輯器、通知與桌面控制
==============================

.. contents:: 本頁內容
   :local:
   :depth: 1

錄製器
------

錄製器會觀察你在瀏覽器中的操作，並寫出動作檔草稿。

.. code-block:: python

    from je_web_runner import execute_one, get_webdriver_manager

    get_webdriver_manager("chrome").webdriver_wrapper.to_url("https://example.com")
    execute_one(["WR_recorder_start"])
    input("操作頁面後，在這裡按 Enter")
    execute_one(["WR_recorder_save", {"output_path": "draft.json"}])

* 會記錄點擊、輸入的值、選擇、核取方塊、Enter 之類的具名按鍵，以及網址變更。
* 以 **Alt+點擊** 選取元素時，記錄的是對它文字的檢查，而不是點擊。
* 在 Playwright 上使用 ``WR_pw_recorder_start`` 與 ``WR_pw_recorder_save``，草稿會使用 ``WR_pw_*`` 指令。
* 錄製內容保存在頁面中。整頁重新載入後，請先儲存或以 ``WR_recorder_pull_events`` 取出事件，再重新啟動錄製器。
* 密碼、卡號、權杖等值會被遮蔽。分享草稿前仍請先看過一遍。

編輯器
------

**JSON schema。** ``webrunner --export-schema action-schema.json`` 會寫出包含所有指令與引數的 schema。儲存庫的 ``docs/ide/`` 有 VS Code 與 JetBrains 的設定。

**語言伺服器。** ``webrunner-lsp`` （``python -m je_web_runner.action_lsp``）可用於任何支援 LSP 的編輯器：

* 補全指令名稱、引數名稱與變數
* 指向指令時顯示說明
* 輸入時顯示 linter 的檢查結果，並可快速修正舊名稱
* 格式化

``docs/ide/action-lsp.md`` 說明如何連接編輯器。

通知與工單
----------

.. code-block:: python

    from je_web_runner import notify_run_summary

    notify_run_summary("https://hooks.example.com/services/your-webhook")

.. list-table::
   :header-rows: 1
   :widths: 46 54

   * - 函式或指令
     - 用途
   * - ``notify_run_summary(webhook_url)`` （``WR_notify_run_summary``）
     - 將通過與失敗的步驟數送到 Slack 或其他 webhook
   * - ``notify_slack``、``notify_webhook``
     - 送出自訂訊息
   * - ``slack_digest`` （``WR_slack_digest_payload``、``WR_slack_digest_teams_card``）
     - 給 Slack 或 Teams 的較長摘要
   * - ``jira_create_failure_issues`` （``WR_jira_create_failure_issues``）
     - 為每個失敗建立 Jira issue
   * - ``emit_from_junit_xml`` （``WR_gh_emit_from_junit_xml``）
     - GitHub Actions 註記（:doc:`../ci/ci_doc`）

Webhook 網址是機密，請從環境變數讀取。

以 AutoControl 控制桌面
-----------------------

有些東西位於頁面之外，例如作業系統的檔案對話框或瀏覽器的密碼對話框。AutoControl（``je_auto_control``）以真實的滑鼠與鍵盤操作它們。

.. code-block:: bash

    pip install je_web_runner[autocontrol]

.. list-table::
   :header-rows: 1
   :widths: 36 64

   * - 指令
     - 用途
   * - ``WR_ac_available``
     - 是否已安裝 AutoControl
   * - ``WR_ac_list_commands``
     - 可使用的 ``AC_*`` 指令
   * - ``WR_ac_run``
     - 執行一個 AutoControl 動作：``["WR_ac_run", [["AC_write", {"write_string": "hello"}]]]``
   * - ``WR_ac_run_actions``
     - 執行一份清單，遇到第一個失敗即停止。
   * - ``WR_ac_fill_native_file_dialog``
     - 在開啟或儲存對話框中輸入 ``file_path`` 並按 Enter
   * - ``WR_ac_assert_image_on_screen``
     - 螢幕上沒有圖片 ``image_path`` 時失敗
   * - ``WR_ac_click_element_native``
     - 以真實的滑鼠點擊元素
   * - ``WR_ac_basic_auth``
     - 回答瀏覽器的使用者名稱與密碼對話框

瀏覽器視窗必須顯示在這台機器上，而且不能被遮住。無頭與遠端的 Selenium 瀏覽器會被拒絕。Playwright 不會說明自己是否為無頭模式，所以請自行以 ``headless=False`` 啟動。

**點擊。** ``WR_ac_click_element_native`` 接受 ``selector`` 與 ``by``，或使用目前元素。它假設頁面縮放為 100 %。頁面有縮放時，請傳入顯示器的縮放比例，例如 ``"scale": 1.25``。

**基本驗證。** 請傳入兩個環境變數的名稱，不要傳入實際的值：

.. code-block:: json

    [["WR_ac_basic_auth", {"username_env": "SITE_USER", "password_env": "SITE_PASSWORD", "url": "${ENV.SITE}"}]]

頁面請以 ``url`` 傳入，因為一般的 ``WR_to_url`` 會卡在對話框直到逾時。網址必須是 HTTPS 或本機位址，且不能包含帳號密碼。值由 ``AC_write_secret`` 輸入，不會出現在日誌與紀錄中。
在 Playwright 上，請改用 ``WR_pw_set_context_options`` 的 ``http_credentials`` 選項。

**會被拒絕的指令。** 啟動程式、載入套件、執行動作檔或呼叫回 WebRunner 的指令，在任何巢狀層級都會被拒絕。AutoControl 動作失敗時會拋出 ``AutoControlBridgeError``。

語言模型
--------

WebRunner 不包含模型，也不包含模型的用戶端。你需要註冊一個接收提示並回傳文字的函式：

.. code-block:: python

    from je_web_runner.utils.ai_assist.llm_assist import set_llm_callable, suggest_locator

    set_llm_callable(my_model)
    print(suggest_locator("<button id='go'>Go</button>", "the Go button"))

.. list-table::
   :header-rows: 1
   :widths: 46 54

   * - 函式
     - 用途
   * - ``suggest_locator(html, description)``
     - 依描述找出元素的定位器
   * - ``llm_self_heal_locator(name, html_provider)``
     - 為失效的已存名稱找出新的定位器
   * - ``generate_actions_from_prompt(request)``
     - 依描述草擬動作清單
   * - ``explain_failure(test_name, error_repr)``
     - 可能的原因、證據與後續步驟

你傳入的內容，包括頁面 HTML，都會送到你註冊的模型。

要讓 AI 用戶端使用 WebRunner，請見 :doc:`../mcp_claude/mcp_claude_doc`。本地瀏覽器代理請見 :doc:`local_agent_doc`。
