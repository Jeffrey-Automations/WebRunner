安裝
====

WebRunner 需要 Python **3.11 以上** 和一個瀏覽器。

.. code-block:: bash

    pip install je_web_runner        # 穩定版
    pip install je_web_runner_dev    # 跟隨 dev 分支

推送到 ``dev`` 的變更通過測試，且改動了套件內容時，就會發佈新的 ``je_web_runner_dev``。兩者只能擇一安裝，因為它們包含相同的模組。

檢查是否安裝成功：

.. code-block:: bash

    webrunner --list-commands

會安裝什麼
----------

以下套件會隨 WebRunner 一起安裝：

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 套件
     - 用途
   * - ``selenium``
     - 預設的瀏覽器後端
   * - ``webdriver-manager``
     - 下載瀏覽器驅動程式
   * - ``requests``
     - HTTP 指令與通知
   * - ``python-dotenv``
     - ``.env`` 檔
   * - ``defusedxml``
     - 安全地讀取 XML
   * - ``Pillow``
     - 比較截圖
   * - ``je_action_core``
     - 動作執行器的核心

同時會安裝指令 ``webrunner`` （也可用 ``web_runner``）、``webrunner-mcp``、``webrunner-lsp`` 與
``webrunner-issue-worker``，以及一個 pytest 外掛。專案沒有啟用時，外掛不會有任何作用（:doc:`../ci/ci_doc`）。

選用套件
--------

只在用到該功能時安裝。指令缺少所需的套件時，執行時會說明。

.. list-table::
   :header-rows: 1
   :widths: 45 55

   * - 安裝方式
     - 用途
   * - ``pip install playwright``，再執行 ``python -m playwright install``
     - Playwright 後端（``WR_pw_*``）與非同步執行（``WR_apw_*``）
   * - ``pip install je_web_runner[autocontrol]``
     - 真實的滑鼠、鍵盤與螢幕（``WR_ac_*``）
   * - ``pip install Appium-Python-Client``
     - 行動裝置（``WR_appium_*``）
   * - ``pip install sqlalchemy``
     - 資料庫檢查（``WR_db_*``）
   * - ``pip install faker``
     - 隨機測試資料（``WR_faker_*``）
   * - ``pip install testcontainers``
     - 用完即丟的 Postgres 與 Redis（``WR_tc_*``）
   * - ``pip install locust``
     - 負載測試（``WR_locust_*``）
   * - ``pip install opentelemetry-sdk``
     - 為每個動作產生 trace span
   * - ``pip install websocket-client``
     - 在背景接收 CDP 事件
   * - ``pip install tzdata``
     - 在 Windows 上使用具名時區（``WR_dst_boundary_test_*``）

瀏覽器與驅動程式
----------------

.. list-table::
   :header-rows: 1
   :widths: 25 20 20 35

   * - 瀏覽器
     - Selenium 名稱
     - Playwright 名稱
     - 說明
   * - Google Chrome
     - ``chrome``
     - ``chromium``
     -
   * - Chromium
     - ``chromium``
     - ``chromium``
     -
   * - Mozilla Firefox
     - ``firefox``
     - ``firefox``
     -
   * - Microsoft Edge
     - ``edge``
     - ``chromium``
     -
   * - Apple Safari
     - ``safari``
     - ``webkit``
     - Safari 只能在 macOS 執行，並自帶驅動程式。Playwright 的 WebKit 是引擎，不是 Safari。
   * - Internet Explorer
     - ``ie``
     - 不支援
     - 舊版

預設以 ``webdriver-manager`` 下載驅動程式。在 ``WR_new_driver`` 加上 ``"install_driver": false``，就改由 Selenium Manager
處理，例如無法連到下載主機的電腦：

.. code-block:: json

    [["WR_new_driver", {"webdriver_name": "chrome", "install_driver": false}]]

WebRunner 可在 Windows、macOS、Linux 與 Raspberry Pi 上執行。
