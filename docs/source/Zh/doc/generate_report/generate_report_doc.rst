報告
====

最快的方式是使用命令列：

.. code-block:: bash

    webrunner -d actions/ --report reports/run

在 Python 或動作檔中，先啟用紀錄、執行動作，再寫出報告：

.. code-block:: json

    [
      ["WR_set_record_enable", {"set_enable": true}],
      ["WR_new_driver", {"webdriver_name": "chrome"}],
      ["WR_to_url", {"url": "https://example.com"}],
      ["WR_quit_all"],
      ["WR_generate_all_reports", {"base_name": "reports/run"}]
    ]

格式
----

``base`` 代表你指定的名稱。

.. list-table::
   :header-rows: 1
   :widths: 14 34 34 18

   * - 格式
     - 檔案
     - Python 函式
     - 適合
   * - HTML
     - ``base.html``
     - ``generate_html_report(base)``
     - 閱讀
   * - 互動式
     - ``base.html``；從命令列執行時為 ``base_interactive.html``
     - ``generate_interactive_html_report(base)``
     - 尋找原因
   * - JSON
     - ``base_success.json``、``base_failure.json``
     - ``generate_json_report(base)``
     - 供其他程式使用
   * - XML
     - ``base_success.xml``、``base_failure.xml``
     - ``generate_xml_report(base)``
     - 供其他程式使用
   * - JUnit
     - ``base_junit.xml``
     - ``generate_junit_xml_report(base)``
     - CI 系統
   * - Allure
     - 目錄中的一個結果檔
     - ``generate_allure_report(directory)``
     - Allure

這些函式都從 ``je_web_runner`` 匯入，也各有加上 ``WR_`` 前綴的指令。``generate_html()``、``generate_json()``、``generate_xml()``、``generate_junit_xml()``
與 ``generate_allure()`` 回傳內容而不寫入檔案。

沒有紀錄時，報告函式會拋出例外，通常是因為沒有啟用紀錄。

.. note::

   報告列出對瀏覽器的呼叫，以及動作檔中沒有這類呼叫的指令，例如 ``WR_assert_var`` 或 HTTP 斷言。請見
   :doc:`../test_record/test_record_doc`。

一次產生所有格式
----------------

.. code-block:: python

    from je_web_runner.utils.generate_report.report_manifest import generate_all_reports

    generate_all_reports("reports/run", allure_dir="reports/allure")

同時會寫出 ``reports/run.manifest.json``，記錄每種格式對應的檔案。沒有 ``allure_dir`` 時不產生 Allure。

互動式報告
----------

它是單一 HTML 檔，不需要網路，也不使用指令碼：

.. code-block:: python

    from je_web_runner import generate_interactive_html_report

    generate_interactive_html_report(
        "run", screenshot_dir="failures", har_path="run.har", a11y_results="axe.json",
    )

* 每個步驟的時間軸，失敗的步驟會展開，``screenshot_dir`` 中的截圖顯示在所屬的步驟下
* 每個失敗的完整錯誤，兩個值不同時附上比較
* 來自 HAR 檔的網路瀑布圖
* 來自 axe-core 的無障礙違規，依影響程度排列

``screenshot_dir``、``har_path`` 與 ``a11y_results`` 都可省略。``--report-format interactive`` 寫出的報告，從專案設定的
``failure_screenshot_dir`` 取得截圖（:doc:`../cli/cli_doc`）。同一目錄中先前執行留下的失敗截圖不會放入。

.. image:: ../../../_static/intro/report.png
   :alt: 失敗的 WR_assert_var 步驟，含預期值、實際值與頁面截圖
   :width: 100%

JUnit 的細節
------------

每個動作檔是一個以檔案命名的 ``<testsuite>``。步驟的時間是與前一個步驟之間的間隔。不屬於任何檔案的步驟，例如 ``--execute_str`` 的步驟，會組成名為
``webrunner`` 的 suite。

合併
----

``webrunner --merge-reports OUT BASE...`` 合併多次執行的 JSON 與 JUnit 報告。在 Python 中，使用
``je_web_runner.utils.generate_report.report_merge`` 的 ``merge_reports(output_base, bases)``。

趨勢與 pull request 留言
------------------------

.. list-table::
   :header-rows: 1
   :widths: 46 54

   * - ``je_web_runner.utils`` 中的函式
     - 用途
   * - ``trend_dashboard.trend.compute_trend(ledger_path)``、``render_html(trend)``
     - 依紀錄檔計算每天的通過率與耗時，輸出為 HTML 頁面
   * - ``pr_comment.poster.post_or_update_comment(repo, pr_number, body, token)``
     - 在 pull request 留下一則留言，之後的執行會更新它
   * - ``a11y_trend.trend.aggregate_history(history)``、``render_html(points)``
     - 每天的無障礙違規，依影響程度統計
   * - ``perf_drift.drift.detect_drift(metrics)``、``assert_no_regression(report)``
     - 找出效能數字的緩慢退步
   * - ``workspace_lock.lock.build_lock()``、``write_lock``、``diff_locks``
     - 記錄執行時的套件、驅動程式與瀏覽器版本，並比較兩份紀錄
