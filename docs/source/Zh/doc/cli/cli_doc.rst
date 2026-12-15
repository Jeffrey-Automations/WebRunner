命令列介面
==========

概述
----

WebRunner 可以直接從命令列使用 ``je_web_runner`` 模組執行。安裝套件時也會裝上
主控台指令 ``webrunner`` 與 ``web_runner``，旗標、輸出與結束碼都相同，所以
``webrunner -e actions.json`` 等於 ``python -m je_web_runner -e actions.json``
（也可以用 ``pipx run --spec je_web_runner webrunner``）。

指令
----

**執行單一 JSON 動作檔案：**

.. code-block:: bash

    python -m je_web_runner -e actions.json
    python -m je_web_runner --execute_file actions.json

**執行目錄中所有 JSON 檔案：**

.. code-block:: bash

    python -m je_web_runner -d ./actions/
    python -m je_web_runner --execute_dir ./actions/

**直接執行 JSON 動作字串：**

.. code-block:: bash

    python -m je_web_runner --execute_str '[["WR_get_webdriver_manager", {"webdriver_name": "chrome"}], ["WR_quit"]]'

指令參考
--------

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - 旗標
     - 簡寫
     - 說明
   * - ``--execute_file``
     - ``-e``
     - 執行單一 JSON 動作檔案
   * - ``--execute_dir``
     - ``-d``
     - 執行目錄中所有 JSON 檔案
   * - ``--execute_str``
     -
     - 直接執行 JSON 動作字串

.. note::

   在 Windows 上，``--execute_str`` 選項可能需要雙重 JSON 解析（因 shell 跳脫字元）。
   WebRunner 會自動處理此情況。

錯誤處理
--------

若未提供任何參數，WebRunner 會引發 ``WebRunnerExecuteException``。
所有錯誤會輸出到 stderr，程序以代碼 1 退出。

失敗的動作不會中止所在的清單：其餘動作會繼續執行，``-d`` 的其餘檔案也是。全部執行完之後，
只要有任何失敗，程序就以代碼 1 退出並印出 ``error: N action(s) or file(s) failed``，否則以 0 退出。

執行設定
--------

``--var NAME=VALUE`` 設定動作檔以 ``${NAME}`` 讀取的變數；可重複使用，``VALUE`` 能解析成
JSON 時就當作 JSON（``3``、``true``、``[1, 2]``），否則就是文字本身。``--env NAME`` 會在
執行前載入 ``.env.NAME``\ （位於 ``--env-dir``，預設為工作目錄），供 ``${ENV.KEY}`` 使用。

``--dataset FILE``\ （任意位置的 ``.csv`` 或 ``.json`` 檔）會讓每個沒有自己 ``meta.dataset``
的檔案對每一列執行一次，以 ``${ROW.column}`` 讀取該列。

``--locators FILE``\ （可重複）在執行前載入定位器檔：內容是
``name: {"by": ..., "value": ...}`` 的 JSON 物件。之後動作檔可以用任一後端依記錄名稱查找
的指令，以名稱找到這些元素。``WR_load_locators`` 則是在動作檔內做同一件事。

``--fail-fast`` 會在檔案中第一個動作失敗後跳過其餘動作（``meta.teardown`` 照樣執行），
並且在 ``-d`` 執行中不再啟動第一個失敗檔案之後的檔案；沒執行的檔案數會印到 stderr。
在 thread 與 process 平行模式下，已經在跑的檔案會跑完，尚未啟動的則不再執行。
``--parallel-mode async`` 會執行每一個檔案。

宣告了 ``meta.depends_on`` 的檔案會依相依順序執行。``--parallel`` 大於 1（或
``--parallel-mode async``）時改為逐層執行：同一層的檔案只相依於前面各層的檔案，每一層
作為一批交給平行池。相依的檔案失敗時，該檔案會被跳過並算作失敗。

專案設定檔
----------

執行的預設值可以放在工作目錄的 ``webrunner.toml``，或 ``pyproject.toml`` 的
``[tool.webrunner]`` 表格裡。旗標優先於設定檔，設定檔優先於內建預設；沒有設定檔時行為完全
不變。``--config FILE`` 指定另一個檔案，``--no-config`` 則不讀取任何設定檔。設定檔必須位於
工作目錄之內；工作目錄之外的路徑會被拒絕。

.. code-block:: toml

    # webrunner.toml (in pyproject.toml the same keys go under [tool.webrunner])
    env = "staging"                 # load .env.staging before the run
    fail_fast = true
    retries = 1
    retry_backoff = 0.5
    failure_screenshot_dir = "artifacts/failures"
    failure_bundle_dir = "artifacts/bundles"
    isolate_files = true
    report = "reports/run"
    ledger = ".webrunner/ledger.json"
    parallel = 4
    parallel_mode = "process"
    exclude_tag = ["sub-flow"]

    [vars]
    base = "${ENV.BASE_URL}"
    user = "alice"

``vars`` 會成為變數（同名時 ``--var`` 優先）。``locators`` 是執行前載入的定位器檔清單
（``--locators`` 會再加上去）。``report``、``ledger``、``parallel``、
``parallel_mode``、``tag`` 與 ``exclude_tag`` 取代同名旗標的預設值。``env``、``env_dir``、
``fail_fast``、``retries``、``retry_backoff`` 與 ``failure_screenshot_dir`` 會在第一個動作
之前設定好執行器，``--parallel-mode process`` 的每個工作行程也一樣。未知的鍵或型別錯誤的值
會在任何動作執行之前拋出 ``ProjectConfigError``。沒有該表格、或無法解析的
``pyproject.toml`` 不算設定檔，會被忽略。

Failure bundle
--------------

``--failure-bundle DIR``\ （專案設定檔的 ``failure_bundle_dir``、Python 的
``executor.set_failure_bundle_dir``）會為每個失敗的動作寫一個 zip：動作本身、錯誤文字、它來自
哪個檔案，以及瀏覽器開著時的截圖與頁面 HTML。失敗動作的紀錄會寫出 zip 的路徑。動作以檔案中
的寫法保存，``${placeholders}`` 不會被代換；錯誤文字、截圖與 HTML 則是執行當下的內容，所以請把
bundle 當成日誌看待。只是被跳過（fail-fast）或沒有執行（``--step`` 的 ``q``）的動作不會產生
bundle，也不會產生失敗截圖。

檔案隔離
--------

預設情況下，一次執行中的檔案共用執行器的變數與已存定位器的表，所以某個檔案可能只因為前一個
檔案留下了東西才通過。``--isolate-files``\ （專案設定檔的 ``isolate_files``）讓每個檔案各有
一份：它從這次執行設定好的內容開始（``--var``、設定檔、``--locators``），它設定或儲存的東西隨
檔案結束而消失。用 ``WR_call_file`` 呼叫的檔案仍與呼叫者共用；瀏覽器不在隔離範圍內，前一個
檔案沒關的 driver 對下一個檔案仍是開著的。它適用於循序執行與 ``--parallel-mode process`` 的
工作行程；執行緒池與 ``--parallel-mode async`` 會拒絕它，因為檔案同時共用一個行程。

選擇後端
--------

``--backend playwright``\ （或 ``selenium``；專案設定檔的 ``backend``）會在執行前把每個動作檔翻譯成
該後端的指令：檔案的動作、區塊內的動作、``meta.setup`` / ``meta.teardown``，以及透過
``WR_call_file`` 呼叫到的檔案。不操作任一瀏覽器的指令原樣通過。含有沒有忠實對應指令的檔案會在任何
動作執行之前整份被拒絕，訊息會列出每個這樣的指令、位置與原因；使用 ``-d`` 時其他檔案照常執行，
結束碼為 1。可翻譯的範圍見 :doc:`../backends/backends_doc`。

逐步執行
--------

``--step`` 會安裝一個逐步器，在清單的每個頂層動作之前、以及每個 ``WR_breakpoint`` 暫停。
暫停時：``n``\ （或 Enter）執行該動作並在下一個之前暫停，``c`` 繼續到下一個
``WR_breakpoint``，``v`` 顯示變數（值最多 100 個字元），``q`` 停止並把其餘動作記為未執行。
區塊內的動作隨區塊一起執行。主控台關閉時會不暫停地繼續執行。沒有 ``--step`` 時，
``WR_breakpoint`` 什麼都不做並回傳 ``false``。``--step`` 不能和大於 1 的 ``--parallel``
或 ``--parallel-mode async`` 一起使用。

命令外掛
--------

``--plugin NAME``\ （可重複）載入已安裝的命令外掛：``je_web_runner.commands`` 群組的
entry point，其值為 ``WR_*`` 名稱對應函式的 dict，或回傳這種 dict 的函式。專案設定檔的
``plugins = [...]`` 效果相同，``--list-plugins`` 會印出已安裝的名稱。不會因為安裝了就被
載入，沒有任何動作指令能載入外掛，重複既有指令名稱的外掛會被拒絕。
``--parallel-mode process`` 的每個工作行程也會載入這些指令。

工具
----

這些旗標不執行動作檔，可以和其他旗標一起使用：

* ``--lint PATH`` 檢查一個動作檔，或目錄底下的每個 ``.json`` 檔，並印出
  ``path: severity [rule] location: message``。有 warning 時以 1 結束；info 不會。
* ``--list-commands`` 印出每個已註冊的 ``WR_*`` 指令，一行一個。
* ``--init DIR`` 把 ``utils/bootstrapper`` 的起始工作區寫進 ``DIR``；既有檔案會保留。
* ``--format PATH`` 把一個動作檔，或目錄底下的每個 ``.json`` 檔，改寫成標準排版，並印出
  有變動的檔案。加上 ``--format-check`` 時不寫入任何東西，有檔案會變動就以 1 結束。
* ``--export-schema FILE`` 寫出動作檔的 JSON schema（指令名稱，以及關鍵字形式的動作其指令
  接受的引數名稱、必填引數與寬鬆的型別）；``--export-command-reference FILE``
  寫出所有 ``WR_*`` 指令的 Markdown 表格。兩者都反映這份安裝中已註冊的指令。

``--lint`` 與 ``--format`` 的目標、``--init`` 的目錄與 ``--export-schema`` 的檔案必須位於工作目錄之內；工作目錄之外的路徑會
以錯誤拒絕，且不寫入任何東西。

報告
----

``--report BASE`` 在執行結束後寫出 JSON、HTML、XML 與 JUnit 報告；``BASE`` 必須位於工作目錄之內。報告由測試紀錄產生，
所以這個旗標會在執行前開啟紀錄，``--parallel-mode process`` 的工作行程也一樣；
動作檔不需要自己呼叫 ``WR_set_record_enable``。

``--report-format LIST`` 選擇要寫出哪些報告：``json``、``html``、``xml``、``junit``\ （沒有
這個旗標時就是這四種）、``allure``\ （結果檔寫在 ``BASE_allure/``）與 ``interactive``
（``BASE_interactive.html``）。

JUnit 報告中每個動作檔是一個 ``<testsuite>``，以檔案命名。步驟的 ``time`` 是距離同一檔案
前一個步驟的時間，suite 的 ``time`` 是最後一步減第一步，兩者都取自紀錄的時間戳。在任何檔案
之外記錄的步驟（``--execute_str``）歸在名為 ``webrunner``、時間為 0 的 suite。

``--merge-reports OUT BASE [BASE ...]`` 把指定基底名稱（例如每個 ``--shard`` 一個）的
``_success.json``、``_failure.json`` 與 ``_junit.xml`` 合併成 ``OUT`` 底下同樣的三個檔案。
JSON 條目依輸入順序重新編號；重複的 JUnit suite 名稱會加上該輸入的名稱。輸入的基底名稱
必須位於工作目錄之內；之外的名稱會被拒絕。

在 TestPioneer 之下執行
-----------------------

TestPioneer 啟動 runner 時會把 ``TEST_PIONEER_ARTIFACT_DIR`` 設為該次執行的輸出目錄。
以相對名稱要求的報告（JSON、XML、HTML、JUnit、Allure、互動式 HTML，以及 ``generate_all_reports``）
會寫到該目錄底下，所需的資料夾會自動建立。絕對路徑，以及會離開該目錄的名稱，則照原樣使用。
沒有設定這個變數時，行為不變。

本機 Agent 任務
---------------

``--agent-task task.json --report results/task`` 執行可驗證的本機任務。
詳見 :doc:`../integrations/local_agent_doc`。
