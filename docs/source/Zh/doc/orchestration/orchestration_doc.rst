平行與分散執行
==============

選擇方式
--------

.. list-table::
   :header-rows: 1
   :widths: 44 56

   * - 需求
     - 使用
   * - 在一台機器上同時執行多個檔案
     - ``--parallel N --parallel-mode process``
   * - 在一個瀏覽器中執行許多輕量檔案
     - ``--parallel N --parallel-mode async``
   * - 將執行分散到多台機器
     - ``--shard INDEX/TOTAL`` （:doc:`../ci/ci_doc`）
   * - 在一個測試中操作多個瀏覽器
     - 多次使用 ``WR_new_driver`` （:doc:`../webdriver_manager/webdriver_manager_doc`）
   * - 使用其他機器上的瀏覽器
     - ``WR_start_remote_driver`` 搭配 Selenium Grid（:doc:`../backends/backends_doc`）
   * - 只重跑失敗的檔案
     - 先用 ``--ledger FILE``，再用 ``--rerun-failed FILE``

預設的平行模式 ``thread`` 讓所有檔案共用同一組瀏覽器包裝器，請勿用於會開啟瀏覽器的檔案。

順序與相依
----------

.. code-block:: json

    {
      "meta": {"tags": ["checkout"], "depends_on": ["login.json"]},
      "webdriver_wrapper": [["WR_to_url", {"url": "https://example.com/cart"}]]
    }

檔案會在它相依的檔案之後執行，相依的檔案以檔名指定。其中一個失敗時，該檔案會被跳過並算作失敗。平行執行時，檔案逐層執行。

非同步執行
----------

``--parallel-mode async`` 啟動一個無頭 Chromium，並讓每個檔案有自己的瀏覽器 context。各檔案就像不同的使用者，有自己的 cookie、儲存空間與分頁。需要 Playwright。

.. code-block:: json

    [
      ["WR_apw_goto", {"url": "https://example.com"}],
      ["WR_apw_assert_title", {"expected": "Example Domain"}]
    ]

* ``WR_apw_*`` 指令在檔案自己的 context 中執行：導覽、點擊、輸入、讀取文字、斷言、等待、分頁、截圖與 WebSocket 訊息。
* 其他 ``WR_*`` 指令在工作執行緒中執行，閘門與重試照常生效。它們和 ``thread`` 模式一樣，共用行程中唯一的一組包裝器。

在 Python 中：

.. code-block:: python

    import asyncio

    from je_web_runner.utils.async_executor import AsyncExecutor

    async def main():
        async with AsyncExecutor(headless=True) as runner:
            record, failed = await runner.run([["WR_apw_goto", {"url": "https://example.com"}]])
            print(failed)

    asyncio.run(main())

``run_many(lists, concurrency=4)`` 同時執行多份清單。

找出不穩定的測試
----------------

紀錄檔保存每次執行中每個檔案的結果：

.. code-block:: python

    from je_web_runner.utils.run_ledger.flaky import flaky_paths

    print(flaky_paths("ledger.json", min_runs=3))     # 曾通過也曾失敗的檔案

協調執行的輔助工具
------------------

以下全部位於 ``je_web_runner.utils``。

.. list-table::
   :header-rows: 1
   :widths: 48 52

   * - 函式或類別
     - 用途
   * - ``multi_user.matrix.run_for_users(actions, user_setups)``
     - 以多個使用者執行相同的動作並比較各步驟
   * - ``ab_run.ab_runner.run_ab(actions, setup_a, setup_b)``
     - 在兩個環境執行相同的動作並比較
   * - ``fanout.run_fan_out(tasks, max_workers)``
     - 平行執行 Python 函式，並取得各自的時間與結果
   * - ``pipeline.load_pipeline(source)``、``pipeline.pipeline.run_pipeline(pipeline, runner)``
     - 依序執行的階段，任何階段都能中止後續階段
   * - ``scheduler.cron_runner.ScheduledRunner``
     - 以固定間隔執行函式
   * - ``watch_mode.watch_loop(directory, on_change)``
     - 檔案變更時呼叫函式
   * - ``event_bus.EventBus(log_path)``
     - 共用目錄的分片之間傳遞訊息
   * - ``throttler.throttler.throttle(name)``
     - 限制同時使用某項服務的分片數量
   * - ``sharding.diff_shard.select_for_changed(paths, base_ref)``
     - 只保留在 git 中變更的檔案
   * - ``test_filter.name_filter.filter_paths(paths, include, exclude)``
     - 以正規表示式挑選檔案
   * - ``k8s_runner.manifest.render_job_yaml(config)``
     - 每個分片一個 Job 的 Kubernetes 設定檔。請在 ``ShardJobConfig`` 傳入自己的 ``image``。
   * - ``process_supervisor.supervisor.ProcessSupervisor().kill_orphans()``
     - 停止遺留的瀏覽器驅動程式。它會停止機器上所有符合且不在 ``protected_pids`` 中的驅動程式。
   * - ``process_supervisor.supervisor.with_watchdog(func, timeout_seconds)``
     - 為函式設定時間上限
   * - ``action_templates.render_template(name, parameters)``
     - 現成的步驟：``login_basic``、``accept_cookies``、``switch_locale``、``close_modal``
   * - ``browser_pool.pool.BrowserPool(factory, size)``
     - 保留已啟動的瀏覽器以供使用
