本地瀏覽器代理
==============

代理會在自己的瀏覽器中執行任務，並自行檢查結果。任務說明從哪裡開始、要做什麼，以及如何判斷成功。步驟可以是固定的，也可以由本地模型選擇。不使用任何雲端服務。

.. contents:: 本頁內容
   :local:
   :depth: 1

執行範例
--------

在儲存庫根目錄提供範例頁面：

.. code-block:: bash

    python -m http.server 8000 --bind 127.0.0.1 --directory examples/agent_demo

在另一個終端機執行任務：

.. code-block:: bash

    python -m je_web_runner --agent-task examples/agent_search.json --report results/search

只有所有成功條件都成立時，結束代碼才是 0。``--report`` 會寫出 ``results/search.agent.json`` 與 ``results/search.agent.html``，失敗的截圖在
``results/search.agent-artifacts``。``--agent-task`` 不能與其他選項併用。

任務
----

.. code-block:: json

    {
      "goal": "Search locally and extract the answer",
      "start_url": "http://127.0.0.1:8000/index.html",
      "steps": [
        {"kind": "click", "selector": "#search"},
        {"kind": "fill", "selector": "#query", "value": "book"},
        {"kind": "click", "selector": "#find"}
      ],
      "extract": {"answer": "#answer"},
      "success": [
        {"kind": "url_contains", "value": "/details.html"},
        {"kind": "extracted_equals", "key": "answer", "value": "42"}
      ]
    }

.. list-table::
   :header-rows: 1
   :widths: 26 74

   * - 欄位
     - 說明
   * - ``goal``、``start_url``、``success``
     - 必填。``start_url`` 為完整的 HTTP 或 HTTPS 網址。
   * - ``steps``
     - ``steps`` 規劃方式所用的動作
   * - ``extract``
     - 要讀取的文字，以名稱對應選擇器
   * - ``backend``
     - ``selenium`` （預設）或 ``playwright``
   * - ``planner``、``model``
     - ``steps`` （預設），或 ``ollama`` 加上模型名稱
   * - ``max_steps``、``timeout``、``action_timeout``
     - 25 步、總共 300 秒、每個動作 15 秒
   * - ``headless``
     - 預設為 ``true``
   * - ``allowed_env``
     - 任務可使用的環境變數名稱

.. list-table::
   :header-rows: 1
   :widths: 26 74

   * - 成功條件
     - 成立的時機
   * - ``url_contains``
     - 網址包含 ``value``
   * - ``visible``
     - ``selector`` 可見
   * - ``text_contains``
     - ``selector`` 的文字（預設為整頁）包含 ``value``
   * - ``extracted_equals``
     - 讀取的文字 ``key`` 等於 ``value``

動作有 ``navigate``、``click``、``fill``、``select``、``check``、``scroll``、``wait``、``extract`` 與 ``done``。選擇器使用 CSS，``frame`` 指定 iframe。完整的 schema 在
``docs/reference/webrunner-agent-schema.json``。

失敗的動作不會重做。在沒有變化的頁面上連續三次選擇相同動作時，執行也會停止。

在 Python 中使用
----------------

.. code-block:: python

    import json
    from pathlib import Path

    from je_web_runner.api.ai import run_agent

    task = json.loads(Path("examples/agent_search.json").read_text(encoding="utf-8"))
    report = run_agent(task, artifact_dir="results/search-artifacts")
    print(report.status, report.extracted)

一個行程一次只執行一個代理。

由本地模型選擇步驟
------------------

#. 安裝 `Ollama <https://ollama.com>`_ 與適合你電腦的模型。
#. 設定 ``OLLAMA_NO_CLOUD=1`` 並重新啟動 Ollama。Ollama 的雲端功能開啟時，代理會拒絕執行。
#. 在任務中設定 ``"planner": "ollama"``，將 ``"model"`` 設為已安裝的名稱，並省略 ``steps``。

模型會看到目標、條件、頁面的縮短版本與最近的步驟，每次回傳一個動作。它無法宣告成功，因為只有條件能決定。它也不能執行 JavaScript、載入套件或操作桌面。

機密
----

以 ``${ENV.NAME}`` 作為值，並將 ``NAME`` 列入 ``allowed_env``。值在動作執行前才填入，不會出現在報告中，模型也看不到。失敗的截圖會遮住表單欄位與已知的機密。

搭配 MCP
--------

``webrunner_run_agent`` 執行任務，``webrunner_observe_page`` 描述開啟的頁面，``webrunner_agent_step`` 執行一個動作。透過 MCP 時，任務上限為 100 步、300 秒，每個動作 15 秒。
請在伺服器的環境中，將 ``WEBRUNNER_AGENT_ALLOWED_ENV`` 設為任務可使用的變數名稱，以逗號分隔。

受管理的瀏覽器工作階段
----------------------

``ManagedBrowserSession`` 供讓其他程式或模型選擇動作的程式使用。它是由 Playwright 操作的無頭 Chromium，只能連到你指定的網站：

.. code-block:: python

    from je_web_runner.api.ai import AgentAction, BrowserOriginPolicy, ManagedBrowserSession

    policy = BrowserOriginPolicy(("https://example.com",))
    with ManagedBrowserSession.open(policy) as session:
        session.perform(AgentAction(kind="navigate", value="https://example.com/"))
        print(session.text("p"))

* 所有流量都經過代理伺服器，每個請求與轉址都會依政策檢查。
* 封鎖 service worker、下載、彈出視窗與對話框。意外出現時會結束工作階段。
* ``text``、``read_value`` 與 ``link`` 回傳最多 8,000 字元的完整值，否則拒絕。絕不回傳密碼、檔案欄位與隱藏欄位。
* ``open_download`` 讀取最大 16 MiB 的檔案，``upload`` 將最多 4 MiB 放入檔案欄位。兩者都不接受磁碟路徑。
* ``freeze_readonly`` 會永久關閉網路，並回傳只能讀取頁面的檢視。請見 ``examples/managed_readonly_review.py``。

它限制的是瀏覽器能連到哪裡，並不會將瀏覽器與作業系統隔離。
