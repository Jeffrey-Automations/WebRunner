Issue worker
============

Issue worker 會取得 GitHub 或 Jira 的 issue，讓本地模型在獨立的儲存庫副本中撰寫變更，執行檢查，然後開啟 pull request。審查與合併由人進行。它絕不合併，也絕不關閉 issue。

它只適用於 WebRunner 儲存庫本身，目標分支為 ``dev``。

.. contents:: 本頁內容
   :local:
   :depth: 1

設定
----

你需要 Git、`Podman <https://podman.io>`_，以及 `Ollama <https://ollama.com>`_ 和一個本地模型。請設定 ``OLLAMA_NO_CLOUD=1`` 並重新啟動 Ollama。

#. 建立容器映像檔。這是唯一會下載東西的步驟：

   .. code-block:: bash

       podman build -f docker/IssueWorker.Containerfile -t localhost/webrunner-issue-worker:local .

#. 將 ``examples/issue-worker.example.json`` 複製為 ``issue-worker.json``，填入模型與機器人帳號。只使用 GitHub 時，請移除 ``jira_*`` 欄位。
#. 將權杖放入檔案所指定的環境變數，例如 ``GITHUB_TOKEN`` 與 ``JIRA_API_TOKEN``。檔案本身不含權杖。GitHub 需要內容、issue 與 pull request 的寫入權限。
#. 在 GitHub 建立標籤 ``automation-ready``、``automation-running``、``automation-review``、``automation-needs-info``、``automation-failed`` 與
   ``automation-cancelled``。
#. 檢查所有設定：

   .. code-block:: bash

       python -m je_web_runner.issue_worker doctor --config issue-worker.json --platform

執行
----

在沒有指派對象且開啟中的 issue 加上標籤 ``automation-ready``，然後：

.. code-block:: bash

    python -m je_web_runner.issue_worker run --config issue-worker.json --dry-run
    python -m je_web_runner.issue_worker run --config issue-worker.json
    python -m je_web_runner.issue_worker watch --config issue-worker.json

.. list-table::
   :header-rows: 1
   :widths: 24 76

   * - 指令
     - 用途
   * - ``run``
     - 處理一個 issue。``--dry-run`` 只列出 issue。
   * - ``watch``
     - 每 60 秒尋找 issue。第一次 Ctrl-C 會完成目前的 issue，第二次立即停止。
   * - ``stop``
     - 通知執行中的 ``watch`` 結束
   * - ``status``
     - 已保存的工作與等待原因
   * - ``health``
     - ``watch`` 是否正常：結束代碼 0 為正常、1 為降級、2 為已停止
   * - ``doctor``
     - 檢查 Git、Podman 與 Ollama，加上 ``--platform`` 也檢查帳號。它不會改變任何東西。
   * - ``retry --issue jira:WR-123``
     - 重試失敗的 issue。請先恢復標籤 ``automation-ready``。
   * - ``retry-review --issue github:123``
     - 繼續處理 pull request 的審查意見。請先恢復 ``automation-review``。
   * - ``metrics``
     - 目前為止的結果。``--since-hours`` 與 ``--issue`` 可縮小範圍，``--report`` 寫出 JSON 與 HTML。

``doctor``、``health`` 與 ``metrics`` 接受 ``--json``。

處理過程
--------

#. 保存標題、描述與留言，並將 issue 指派給機器人。
#. 啟用 ``requirements_enabled`` 時，模型會先寫出摘要、驗收條件與待釐清的問題。有重要的事項不清楚時，issue 會加上 ``automation-needs-info`` 並停止處理。
#. 在未修改的程式碼上執行檢查，以便區分之後的失敗。
#. 模型讀取檔案並提出修補。每一輪之後都會再次執行檢查，最多兩輪。
#. 建立 commit 與 pull request，並在 issue 留言。

每一步之前都會重新讀取 issue。有人修改內容、接手 issue 或移除標籤時，工作就會取消。程式當機後會從中斷處繼續。

標籤 ``automation-manual`` 與 ``automation-blocked`` 可避免 issue 被處理。``priority:high`` 或 ``p1`` 之類的標籤會讓它在佇列中提前。

審查意見
--------

啟用 ``review_enabled`` 時，也會處理自己開啟的 pull request 的意見。它會讀取：

* 針對目前 commit、要求修改或留下意見的審查
* 以 ``/webrunner fix`` 開頭的討論留言
* 失敗的檢查

只採納對儲存庫有寫入權限者的意見。每一輪在同一個分支加上一個 commit，最多三輪。有其他人推送到該分支時就會停止。

如何保護你的電腦
----------------

* 模型沒有 shell，只能讀取檔案、搜尋文字、提出修補，以及要求執行你設定的檢查。
* 工作在獨立的 clone 中進行，不會動到你的工作目錄。
* 檢查在沒有網路、沒有你的憑證的容器中，以一般使用者執行。
* 修補只能變更原始碼、測試、文件與範例。工作流程、鎖定檔、版本與發佈設定受到保護，測試也不能被移除或跳過。pytest 或 Python 會自動載入的檔案（例如 ``conftest.py``）不能新增或變更，
  測試檔也不能宣告 pytest 外掛或 hook。
* 沒有東西可檢查的項目會標示為 ``not run``，而不是通過。
* 存取權杖不會進入模型、容器、Git 設定或報告。

檢查通過不代表變更符合 issue 的要求，這正是審查的目的。

設定項目
--------

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - 設定
     - 說明（預設值）
   * - ``state_dir``、``model``、``github_bot``
     - 必填：保存工作的位置、模型、機器人的登入名稱
   * - ``jira_url``、``jira_projects``、``jira_bot``
     - Jira 網站、允許的專案、機器人的帳號 ID
   * - ``github_token_env``、``jira_email_env``、``jira_token_env``
     - 環境變數的名稱（``GITHUB_TOKEN``、``JIRA_EMAIL``、``JIRA_API_TOKEN``）
   * - ``timeout``、``max_tools``、``repair_rounds``
     - 單一 issue 的上限（3600 秒、100 步、2 輪）
   * - ``max_files``、``max_lines``
     - 單次變更的上限（20 個檔案、1000 行）
   * - ``checks``
     - 必須通過的指令（單元測試、flake8、bandit、mypy）
   * - ``requirements_enabled``
     - 先釐清 issue（``false``）
   * - ``review_enabled``、``max_review_rounds``
     - 處理審查意見（``false``、3 輪）
   * - ``priority_labels``、``queue_aging_per_hour``
     - 各標籤的分數，以及每等待一小時增加的分數（5）
   * - ``poll_seconds``、``review_poll_seconds``
     - 兩次查看之間的時間（60 秒）
   * - ``browser_scenarios``
     - 瀏覽器檢查。容器會啟動你的伺服器，且固定的 :doc:`代理任務 <local_agent_doc>` 必須成功。請見 ``examples/issue-worker-browser.example.json``。

隨 Windows 啟動
---------------

.. code-block:: powershell

    .\scripts\issue_worker_task.ps1 -Action Install -Config .\issue-worker.json
    .\scripts\issue_worker_task.ps1 -Action Start -Config .\issue-worker.json
    .\scripts\issue_worker_task.ps1 -Action Status -Config .\issue-worker.json

這會建立排程工作，在你登入期間執行 ``watch``。它使用儲存庫的 ``.venv\Scripts\python.exe``，或以 ``-Python`` 指定的版本。執行 ``-Action Remove`` 之前，請先執行 ``stop`` 並等待工作結束。
Ollama 與 Podman 需要另外啟動。

在 Python 與 MCP 中使用
-----------------------

.. code-block:: python

    from je_web_runner.api.orchestration import IssueWorker, IssueWorkerConfig

    worker = IssueWorker(IssueWorkerConfig.load("issue-worker.json"))
    try:
        worker.run_once()
    finally:
        worker.close()

MCP 工具 ``webrunner_issue_enqueue``、``webrunner_issue_status`` 與 ``webrunner_issue_metrics`` 使用 ``WEBRUNNER_ISSUE_CONFIG`` 指定的設定檔。它們不會啟動 worker。
修改檔案後，請重新啟動 MCP 伺服器。

以真實環境測試
--------------

``scripts/verify_issue_worker.py`` 以你的模型與真實的容器測試 worker，GitHub 與 Jira 則使用本機替身。請設定 ``WEBRUNNER_ISSUE_MODEL`` 與 ``WEBRUNNER_ISSUE_IMAGE``。測試包含 24 小時的執行，
``--soak-hours 0`` 可略過這部分。
