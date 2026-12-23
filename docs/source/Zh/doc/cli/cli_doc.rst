命令列
======

.. code-block:: bash

    webrunner -e actions.json            # 執行一個檔案
    webrunner -d actions/                # 執行目錄中所有 .json 檔
    webrunner --execute_str '[["WR_note", {"text": "hello"}]]'

``webrunner``、``web_runner`` 與 ``python -m je_web_runner`` 是同一個指令。

全部通過時結束代碼為 0，否則為 1。除非加上 ``--fail-fast``，失敗的動作不會中止檔案，失敗的檔案也不會中止執行。stderr 的最後一行會說明失敗的數量。

.. contents:: 本頁內容
   :local:
   :depth: 1

挑選檔案
--------

以下旗標搭配 ``-d`` 使用。

.. list-table::
   :header-rows: 1
   :widths: 34 66

   * - 旗標
     - 說明
   * - ``--tag A,B``
     - 只執行 ``meta.tags`` 含有其中一個標籤的檔案
   * - ``--exclude-tag A,B``
     - 排除含有任一標籤的檔案
   * - ``--shard INDEX/TOTAL``
     - 只執行其中一份，例如 ``1/4``。分法只取決於路徑，所以在每台機器上都相同。
   * - ``--affected-by KIND:VALUE``
     - 只執行使用這個 ``locator``、``url``、``template`` 或 ``command`` 的檔案，例如 ``locator:login_button``。可重複使用。``@file`` 從檔案讀取，每行一個。
   * - ``--changed-since REF``
     - 自 ``REF`` 以來在 git 中變更的動作檔，以及和它們共用定位器或範本的檔案
   * - ``--impact-cache PATH``
     - 上面兩個旗標的快取，只重新解析有變更的檔案
   * - ``--ledger FILE``
     - 將每個檔案的通過或失敗附加到 JSON 紀錄檔
   * - ``--rerun-failed FILE``
     - 只執行該紀錄檔中列為失敗的檔案
   * - ``--watch DIR``
     - ``DIR`` 中的 JSON 檔變更時重新執行

有 ``meta.depends_on`` 的檔案，會在它指名的檔案之後執行。相依的檔案失敗時，該檔案會被跳過並算作失敗。

平行執行檔案
------------

``--parallel N`` 同時執行最多 N 個檔案，``--parallel-mode`` 決定方式：

.. list-table::
   :header-rows: 1
   :widths: 16 84

   * - 模式
     - 行為
   * - ``thread``
     - 預設。所有檔案共用同一組瀏覽器包裝器，所以只適合不開瀏覽器的檔案，例如 HTTP 檢查。
   * - ``process``
     - 每個檔案在自己的行程中執行，並使用自己的瀏覽器。瀏覽器測試請用這個模式。
   * - ``async``
     - 所有檔案透過 ``WR_apw_*`` 指令共用一個無頭 Chromium，但各有自己的瀏覽器 context。需要 Playwright。請見
       :doc:`../orchestration/orchestration_doc`。

變數與資料
----------

.. list-table::
   :header-rows: 1
   :widths: 34 66

   * - 旗標
     - 說明
   * - ``--var NAME=VALUE``
     - 設定變數，以 ``${NAME}`` 讀取。``VALUE`` 能解析為 JSON 時就是 JSON，否則為文字。可重複使用。
   * - ``--env NAME``
     - 載入 ``.env.NAME``，供 ``${ENV.KEY}`` 使用
   * - ``--env-dir DIR``
     - ``.env`` 檔所在的目錄，預設為工作目錄。
   * - ``--dataset FILE``
     - 對 ``.csv`` 或 ``.json`` 檔的每一列執行一次每個檔案，以 ``${ROW.column}`` 讀取。有自己的 ``meta.dataset`` 的檔案使用自己的。
   * - ``--locators FILE``
     - 執行前載入定位器檔。可重複使用。

執行方式
--------

.. list-table::
   :header-rows: 1
   :widths: 34 66

   * - 旗標
     - 說明
   * - ``--backend selenium|playwright``
     - 執行前將每個動作檔翻譯成該後端的指令。檔案中有無法忠實對應的指令時，整個檔案會被拒絕，訊息會列出這些指令
       （:doc:`../backends/backends_doc`）。
   * - ``--fail-fast``
     - 檔案中第一個動作失敗後跳過其餘動作（``teardown`` 仍會執行），且第一個檔案失敗後不再開始其他檔案。平行執行時，已開始的檔案會執行完。
       ``--parallel-mode async`` 仍會執行所有檔案。
   * - ``--isolate-files``
     - 每個檔案使用自己的變數與已存定位器。瀏覽器不在此限：檔案留下的瀏覽器，下一個檔案仍可使用。適用於循序執行與
       ``--parallel-mode process``。
   * - ``--failure-bundle DIR``
     - 為每個失敗的動作寫出一個 zip：動作、錯誤、截圖與頁面的 HTML
   * - ``--plugin NAME``
     - 載入已安裝的指令外掛（:doc:`../package_manager/package_manager_doc`）。可重複使用。
   * - ``--step``
     - 在每個動作之前和每個 ``WR_breakpoint`` 暫停

預設情況下，同一次執行的檔案共用變數與已存定位器，所以有些檔案可能只因為前面的檔案留下了東西才會通過。``--isolate-files`` 可以找出這種檔案。

失敗包保存了頁面顯示的內容。請像對待日誌一樣處理它，因為其中可能有個人資料。動作以原始寫法保存，佔位符不會展開。

逐步執行時，輸入 ``n`` 或按 Enter 執行該動作，``c`` 繼續到下一個 ``WR_breakpoint``，``v`` 查看變數，``q`` 停止。區塊內的動作隨區塊一起執行。沒有
``--step`` 時，``WR_breakpoint`` 沒有作用，所以遺留在檔案中也不會卡住 CI。

報告
----

.. code-block:: bash

    webrunner -d actions/ --report reports/run

.. list-table::
   :header-rows: 1
   :widths: 34 66

   * - 旗標
     - 說明
   * - ``--report BASE``
     - 執行後以此名稱寫出報告，並會啟用紀錄。
   * - ``--report-format LIST``
     - 可選 ``json``、``html``、``xml``、``junit``、``allure`` 與 ``interactive``。預設為前四種。
   * - ``--merge-reports OUT BASE...``
     - 將多次執行（例如各分片）的 JSON 與 JUnit 報告合併成一組

:doc:`../generate_report/generate_report_doc` 說明這些檔案。

檢查與修改動作檔
----------------

以下旗標不會執行動作。

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - 旗標
     - 說明
   * - ``--lint PATH``
     - 回報檔案或目錄中的錯誤：未知的指令、錯誤或缺少的引數、舊名稱、寫死的網址。有警告時結束代碼為 1。
   * - ``--validate FILE``、``--validate_dir DIR``
     - 只檢查檔案的結構
   * - ``--format PATH``
     - 以標準排版重寫檔案。加上 ``--format-check`` 時不修改，若有檔案需要修改則以 1 結束。
   * - ``--migrate PATH``
     - 替換舊的指令名稱。加上 ``--migrate-dry-run`` 時只回報。
   * - ``--list-commands``
     - 印出所有指令
   * - ``--list-plugins``
     - 印出已安裝的指令外掛
   * - ``--export-schema FILE``
     - 寫出給編輯器使用的動作檔 JSON schema
   * - ``--export-command-reference FILE``
     - 寫出所有指令的 Markdown 表格
   * - ``--init DIR``
     - 寫出起始專案（:doc:`../create_project/create_project_doc`）
   * - ``--agent-task FILE``
     - 執行本地瀏覽器代理的任務（:doc:`../integrations/local_agent_doc`）

``--lint``、``--format``、``--init``、``--export-schema``、``--export-command-reference``、``--report``、``--merge-reports`` 與
``--config`` 的路徑必須在工作目錄之內。其他路徑會被拒絕，也不會寫入任何東西。

專案設定
--------

預設值可寫在工作目錄的 ``webrunner.toml``，或 ``pyproject.toml`` 的 ``[tool.webrunner]`` 表格。``--config FILE`` 指定其他檔案，``--no-config`` 則不讀取。
旗標優先於設定檔。

.. code-block:: toml

    # webrunner.toml
    env = "staging"
    backend = "selenium"
    fail_fast = true
    isolate_files = true
    retries = 1
    retry_backoff = 0.5
    failure_screenshot_dir = "artifacts/failures"
    failure_bundle_dir = "artifacts/bundles"
    report = "reports/run"
    ledger = ".webrunner/ledger.json"
    parallel = 4
    parallel_mode = "process"
    tag = ["smoke"]
    exclude_tag = ["sub-flow"]
    locators = ["locators.json"]
    plugins = ["my_checks"]

    [vars]
    base = "${ENV.BASE_URL}"
    user = "alice"

這裡只有 ``env_dir`` 沒有列出。``retries``、``retry_backoff`` 與 ``failure_screenshot_dir`` 沒有對應的旗標。未知的鍵或型別錯誤的值，會在開始之前以
``ProjectConfigError`` 中止執行。

``--isolate-files`` 不能搭配 thread 或 async 模式，``--step`` 不能搭配任何平行執行。

TestPioneer 設定的輸出目錄
--------------------------

TestPioneer 啟動 WebRunner 時會設定環境變數 ``TEST_PIONEER_ARTIFACT_DIR``。相對名稱的報告會寫到該目錄之下，絕對名稱則照原樣使用。
