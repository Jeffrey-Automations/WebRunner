MCP 伺服器
==========

MCP 伺服器讓 Claude Code 或 Claude Desktop 之類的 AI 用戶端撰寫、檢查並執行動作檔。它透過標準輸入與輸出使用
`Model Context Protocol <https://modelcontextprotocol.io>`_。

.. contents:: 本頁內容
   :local:
   :depth: 1

連接用戶端
----------

伺服器由用戶端以 ``webrunner-mcp`` 或 ``python -m je_web_runner.mcp_server`` 啟動。

**Claude Code**，套用到所有專案：

.. code-block:: bash

    claude mcp add --scope user webrunner -- python -m je_web_runner.mcp_server

只用於單一專案時，將以下內容放入專案根目錄的 ``.mcp.json``。**Claude Desktop** 在 ``claude_desktop_config.json`` 使用相同的內容，檔案位於 macOS 的
``~/Library/Application Support/Claude/``，或 Windows 的 ``%APPDATA%/Claude/``。

.. code-block:: json

    {
      "mcpServers": {
        "webrunner": {
          "command": "python",
          "args": ["-m", "je_web_runner.mcp_server"]
        }
      }
    }

用戶端找不到時，請使用已安裝 WebRunner 的 Python 的完整路徑。之後重新啟動用戶端。在 Claude Code 中，``/mcp`` 會顯示伺服器是否已連線。

可以要求什麼
------------

* 「檢查 ``actions/login.json``，並修正回報的問題。」
* 「以無頭 Chrome 開啟 example.com，並寫出檢查標題的動作檔。」
* 「為這份動作清單的定位器評分，低於 60 的請提出更好的寫法。」
* 「將這個檔案翻譯成 Playwright。」

瀏覽器在多次呼叫之間保持開啟，直到執行 ``WR_quit_all``，因此用戶端可以逐步操作。

工具
----

伺服器預設註冊 31 個工具。

.. list-table::
   :header-rows: 1
   :widths: 44 56

   * - 工具
     - 用途
   * - **執行**
     -
   * - ``webrunner_run_actions``
     - 在真實的瀏覽器中執行動作清單
   * - ``webrunner_run_action_files``
     - 執行磁碟上的動作檔
   * - ``webrunner_list_commands``
     - 列出執行器的所有指令（共 1203 個）
   * - **撰寫與檢查**
     -
   * - ``webrunner_lint_action``、``webrunner_lint_action_file``
     - 找出清單或檔案中的錯誤
   * - ``webrunner_validate_action``
     - 檢查清單或文件的結構
   * - ``webrunner_format_actions``
     - 標準排版
   * - ``webrunner_locator_strength``、``webrunner_score_action_locators``
     - 為定位器評 0 到 100 分
   * - ``webrunner_parse_markdown``、``webrunner_render_template``
     - 由一般文字或範本產生動作
   * - ``webrunner_pom_from_html``
     - 由 HTML 產生 Page Object
   * - ``webrunner_translate_backend``
     - Selenium 與 Playwright 之間的嚴格翻譯
   * - ``webrunner_translate_actions_to_playwright``、``webrunner_translate_python_to_playwright``
     - 較簡單的改寫，供之後修改
   * - **結果**
     -
   * - ``webrunner_cluster_failures``、``webrunner_compute_trend``
     - 將失敗分組；通過率的變化
   * - ``webrunner_summary_markdown``、``webrunner_a11y_diff``
     - Pull request 摘要；新的無障礙違規
   * - ``webrunner_validate_response``
     - 將 JSON 與 schema 比較
   * - ``webrunner_scan_pii``、``webrunner_redact_pii``
     - 找出或移除文字中的個人資料
   * - **CI**
     -
   * - ``webrunner_diff_shard``、``webrunner_partition_shard``、``webrunner_render_k8s``
     - 挑選有變更的檔案、分割檔案、寫出 Kubernetes Job
   * - **本地代理** （:doc:`../integrations/local_agent_doc`）
     -
   * - ``webrunner_observe_page``、``webrunner_agent_step``、``webrunner_run_agent``
     - 查看頁面、執行一步、執行整個任務
   * - **Issue worker** （:doc:`../integrations/issue_worker_doc`）
     -
   * - ``webrunner_issue_enqueue``、``webrunner_issue_status``、``webrunner_issue_metrics``
     - 將 issue 排入佇列、讀取工作、讀取歷史

執行工具會回傳 ``stdout``、結果的 ``record``，以及列出失敗動作的 ``failed``。有任何失敗時，``isError`` 為 true。

資源與提示
----------

.. list-table::
   :header-rows: 1
   :widths: 44 56

   * - 名稱
     - 內容
   * - ``webrunner://commands``
     - 指令參考
   * - ``webrunner://commands/{name}``
     - 單一指令的簽名、說明，以及伺服器是否拒絕它
   * - ``webrunner://schema/action``
     - 動作檔的 JSON schema
   * - ``webrunner://guide/action-language``
     - 撰寫動作檔的指南
   * - 提示 ``write_action_file``
     - 接受 ``goal`` 與選填的 ``start_url``
   * - 提示 ``fix_failing_action_file``
     - 接受 ``action_json`` 與 ``failure_text``
   * - 提示 ``explain_action_file``
     - 接受 ``action_json``

安全
----

用戶端會依它讀到的文字行動，而網頁中可能藏有寫給它的指示。因此執行工具會拒絕以下指令，在巢狀清單與檔案中也一樣：

* 載入套件
* 重新開啟指令碼閘門
* 控制桌面（``WR_ac_*``，但 ``WR_ac_available`` 與 ``WR_ac_list_commands`` 除外）
* 會連線到引數指定的主機，或啟動本機行程的函式庫指令，以及 ``WR_lighthouse_run``

一般的瀏覽器指令可以使用，包括 JavaScript。請只連接你信任的用戶端，也不要使用已登入重要服務的瀏覽器設定檔。

兩個環境變數可以改變這些行為，請設定在伺服器項目的 ``env`` 中：

.. list-table::
   :header-rows: 1
   :widths: 44 56

   * - 變數
     - 作用
   * - ``WEBRUNNER_MCP_ALLOW_UNSAFE_COMMANDS=1``
     - 允許上述被拒絕的指令
   * - ``WEBRUNNER_MCP_ROOT=<directory>``
     - 只能讀寫這個目錄內的檔案，暫存目錄仍可寫入。瀏覽器或 Playwright 自己的行程寫入的檔案不在此限。

自訂工具
--------

.. code-block:: python

    from je_web_runner.mcp_server import McpServer, build_browser_tools, build_default_tools
    from je_web_runner.mcp_server.server import Tool, serve_stdio

    def echo(arguments):
        return {"echo": arguments["text"]}

    server = McpServer()
    for tool in build_default_tools() + build_browser_tools():
        server.register(tool)
    server.register(Tool(
        name="my_echo",
        description="Echo a text.",
        input_schema={
            "type": "object",
            "properties": {"text": {"type": "string"}},
            "required": ["text"],
        },
        handler=echo,
    ))
    serve_stdio(server=server)

存成檔案，並讓用戶端執行它，取代 ``-m je_web_runner.mcp_server``。伺服器在呼叫處理函式前，會依 ``input_schema`` 檢查引數。要回報失敗，請拋出例外，或回傳
``ToolResult(value, is_error=True)``。

問題排除
--------

.. list-table::
   :header-rows: 1
   :widths: 38 62

   * - 症狀
     - 處理方式
   * - 用戶端沒有列出工具
     - 手動啟動伺服器，它應該等待輸入而不會結束。接著檢查用戶端設定中的 Python 路徑。
   * - 工具回傳 ``isError``
     - 結果的文字說明了原因：動作失敗，或指令被拒絕。
   * - 看不到印出的文字
     - 動作的輸出在結果的 ``stdout`` 中，其他輸出都送到 stderr

協定版本
--------

伺服器支援無狀態版本 ``2026-07-28``，以及 ``2024-11-05`` 到 ``2025-11-25`` 的交握版本。用戶端在交握時要求未知的版本，會得到 ``2025-11-25``。
