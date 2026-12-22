在 CI 中執行
============

測試失敗時 ``webrunner`` 以代碼 1 結束，所以任何 CI 系統都能執行它。本頁說明 pytest、GitHub Actions、容器映像檔，以及如何把一次執行分散到多台機器。

.. contents:: 本頁內容
   :local:
   :depth: 1

pytest
------

WebRunner 會安裝一個 pytest 外掛，把每個動作檔變成一個測試。專案指定目錄之前，它不會有任何作用：

.. code-block:: toml

    [tool.pytest.ini_options]
    webrunner_action_paths = ["actions"]

或只在單次執行時使用 ``pytest --webrunner-actions actions``。``actions/login.json`` 的測試名稱是 ``actions/login.json::login``。

* 有動作失敗時測試就失敗，並列出失敗的動作與錯誤。
* ``meta`` 的作用與命令列相同。每個測試有自己的變數。
* ``meta.tags`` 會成為標記，所以可以用 ``pytest -m smoke``。每個動作檔也都有 ``webrunner`` 標記。
* ``meta.skip`` 會跳過測試並附上原因。
* ``--webrunner-fail-fast`` 讓每個檔案在第一個動作失敗時停止。

不是動作檔的 JSON 檔會被忽略。只供 ``WR_call_file`` 呼叫的檔案若位於上述路徑之下，也會變成測試。請把這種檔案放在別處，或加上 ``meta.skip``。

GitHub Actions
--------------

儲存庫本身就是一個 action，會安裝 WebRunner 並執行一個目錄的動作檔：

.. code-block:: yaml

    - uses: actions/checkout@<commit sha>
    - uses: Jeffrey-Automations/WebRunner@<commit sha>
      with:
        actions-dir: actions
        report: reports/run

.. list-table::
   :header-rows: 1
   :widths: 24 20 56

   * - 輸入
     - 預設值
     - 說明
   * - ``actions-dir``
     - 必填
     - 動作檔的目錄
   * - ``python-version``
     - ``3.12``
     - 要設定的 Python 版本。留空則使用 runner 上現有的版本。
   * - ``channel``
     - ``stable``
     - ``dev`` 會安裝 ``je_web_runner_dev``
   * - ``package-version``
     - 最新版
     - 指定確切的版本
   * - ``report``
     - 無
     - 報告的基本名稱。檔案會上傳為 artifact。
   * - ``report-format``
     - ``json,html,xml,junit``
     - 同 ``--report-format``
   * - ``shard``
     - 無
     - 同 ``--shard``
   * - ``parallel``、``parallel-mode``
     - 無
     - 同名稱相同的旗標
   * - ``tag``、``exclude-tag``
     - 無
     - 同名稱相同的旗標
   * - ``fail-fast``
     - ``false``
     - ``true`` 會傳入 ``--fail-fast``
   * - ``extra-args``
     - 無
     - 其他旗標，以空格分隔。值不能含有空格。
   * - ``artifact-name``
     - 自動決定
     - 上傳的 artifact 名稱

輸出為 ``exit-code`` 與 ``artifact-name``。這個 action 可在 Linux 與 Windows runner 上執行，並使用其中已安裝的瀏覽器。請以無頭模式啟動：
``"options": ["--headless=new"]``。

失敗的測試可以在 pull request 上顯示為註記。寫出 JUnit 報告後執行：

.. code-block:: python

    from je_web_runner.utils.ci_annotations.github_annotations import emit_from_junit_xml

    emit_from_junit_xml("reports/run_junit.xml")

分散執行
--------

讓每台機器執行一個分片，再合併報告：

.. code-block:: bash

    webrunner -d actions/ --shard 1/4 --report reports/shard1     # 機器 1
    webrunner -d actions/ --shard 2/4 --report reports/shard2     # 機器 2，以此類推

    webrunner --merge-reports reports/all reports/shard1 reports/shard2 reports/shard3 reports/shard4

``examples/ci/webrunner-shards.yml`` 是完成這件事的完整 GitHub Actions 工作流程。

用 ``--changed-since origin/main`` 可以只執行受變更影響的測試。

容器映像檔
----------

每個正式版都會發佈一個映像檔，內含 Chromium、驅動程式與 ``webrunner``：

.. code-block:: bash

    docker run --rm --shm-size=1g -v "$PWD:/work" ghcr.io/jeffrey-automations/webrunner-runner -d actions --report reports/run

* ``latest`` 是最新的正式版。每個版本也有自己的標籤，例如 ``:0.0.99``：需要每次執行都相同時請使用它。映像檔是為 ``amd64`` 建立的。

* 容器以使用者 65532 在 ``/work`` 中執行，掛載的目錄必須讓它可以寫入。在 Linux 上，加上 ``--user "$(id -u):$(id -g)"`` 是簡單的做法。
* 啟動瀏覽器時加上 ``"install_driver": false``，以及選項 ``--headless=new``、``--no-sandbox`` 與 ``--disable-dev-shm-usage``。

Kubernetes 輔助工具 ``ShardJobConfig`` 預設使用這個映像檔，除非你傳入另一個。

需要其他版本或平台時可以自行建立，需要 BuildKit：

.. code-block:: bash

    docker build -f docker/Runner.Containerfile --build-arg WEBRUNNER_PACKAGE=je_web_runner_dev -t webrunner-runner docker

Selenium Grid
-------------

``docker/docker-compose.yml`` 會啟動 Selenium Grid 4，包含一個 hub、一個 Chrome 節點與一個 Firefox 節點。設定列在 ``docker/.env.example``。以
``WR_start_remote_driver`` 連線（:doc:`../backends/backends_doc`）。
