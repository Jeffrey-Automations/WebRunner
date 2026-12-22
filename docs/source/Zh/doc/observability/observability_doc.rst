診斷失敗
========

每次失敗的證據
--------------

.. code-block:: toml

    # webrunner.toml
    failure_screenshot_dir = "artifacts/failures"
    failure_bundle_dir = "artifacts/bundles"

* **截圖**：每個失敗的動作一張 PNG，以時間與指令命名。Playwright 正在錄製 trace 時（``WR_pw_tracing_start``），會在旁邊存下目前為止的 trace。
* **失敗包**：每個失敗的動作一個 zip，內含動作、錯誤、截圖與頁面的 HTML。

在 Python 中，使用 ``executor.set_failure_screenshot_dir(path)`` 與 ``executor.set_failure_bundle_dir(path)``。

以下工具把一次執行整理成方便查看的形式：

.. list-table::
   :header-rows: 1
   :widths: 46 54

   * - ``je_web_runner.utils`` 中的函式
     - 用途
   * - ``replay_studio.replay_studio.export_replay_studio(output_path, screenshot_dir=...)``
     - 附截圖的步驟時間軸，輸出為單一 HTML 檔
   * - ``failure_bundle.bundle.FailureBundle(test_name, error_repr)``
     - 自行製作失敗包：加入截圖、DOM、主控台、網路或任何檔案，再呼叫 ``write(path)``
   * - ``failure_cluster.clustering.cluster_failures(failures)``
     - 將原因相同的失敗分組，忽略訊息中的時間、路徑與數字
   * - ``har_diff.har_diff.diff_har_files(left, right)``
     - 兩個 HAR 檔之間新增、移除或狀態改變的請求
   * - ``observability.timeline.build(spans, console, responses)``
     - 依時間合併 span、主控台訊息與回應

主控台與網路
------------

.. code-block:: json

    [
      ["WR_new_driver", {"webdriver_name": "chrome", "enable_bidi": true}],
      ["WR_event_capture_start"],
      ["WR_to_url", {"url": "https://example.com"}],
      ["WR_assert_no_console_errors"],
      ["WR_assert_no_5xx"]
    ]

在 Playwright 上使用相同的名稱，前綴改為 ``WR_pw_``。

儀表板
------

**即時進度** 在執行期間顯示目前行程的紀錄：

.. code-block:: python

    from je_web_runner.utils.dashboard.live_dashboard import start_dashboard

    start_dashboard("127.0.0.1", 8080)

**歷史紀錄** 顯示各次執行、每日通過率、不穩定的測試、隔離清單、定位器、排程與分類結果。它讀取其他模組寫出的檔案：

.. code-block:: python

    from je_web_runner import DashboardConfig, DashboardServer

    server = DashboardServer(DashboardConfig(ledger_path="ledger.json", quarantine_path="quarantine.json"))
    server.start()
    print(server.url)

.. image:: ../../../_static/intro/dashboard.png
   :alt: 總覽頁：執行次數、通過率、失敗與不穩定的測試，以及每日通過率
   :width: 100%

.. list-table::
   :header-rows: 1
   :widths: 34 66

   * - ``DashboardConfig`` 欄位
     - 來源
   * - ``ledger_path``
     - ``--ledger`` 的紀錄檔
   * - ``quarantine_path``
     - ``flake_detector`` 的隔離清單
   * - ``locator_findings_path``
     - ``locator_health`` 的報告
   * - ``schedule_path``
     - ``test_scheduler`` 的排程
   * - ``triage_report_path``
     - ``failure_triage`` 的報告

省略的欄位會顯示空白頁，並說明該設定哪個欄位。相同的資料可從 ``/api/`` 之下以 JSON 取得，例如 ``/api/runs``。

兩個儀表板都監聽 ``127.0.0.1``，而且沒有登入機制。請勿開放給不受信任的網路。它們只回應以 IP 位址、``localhost``、電腦名稱，或啟動時指定的主機名稱
發出的請求；其他名稱會得到狀態碼 403。

OpenTelemetry
-------------

.. code-block:: python

    from je_web_runner.utils.observability.otel_tracing import install_executor_tracing

    install_executor_tracing("my-tests")

每個動作都會成為一個 span。請先安裝 ``opentelemetry-sdk``。預設將 span 輸出到主控台；要送到 collector，請使用
``je_web_runner.utils.observability.otlp_exporter`` 的 ``configure_otlp_export``。

監控與長時間執行
----------------

.. list-table::
   :header-rows: 1
   :widths: 46 54

   * - ``je_web_runner.utils`` 中的函式或類別
     - 用途
   * - ``synthetic_monitoring.monitor.SyntheticMonitor(alert_sink)``
     - 重複執行檢查，在開始失敗或恢復時發出警示
   * - ``memory_leak.detector.detect_growth(driver, action)``
     - 重複執行動作，量測 JavaScript heap 的成長
   * - ``trace_recorder.recorder.TraceRecorder``
     - 開始與停止 Playwright trace
   * - ``csp_reporter.reporter.CspViolationCollector``
     - 收集頁面的 Content Security Policy 違規
