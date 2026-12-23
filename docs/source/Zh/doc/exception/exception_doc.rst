例外
====

WebRunner 核心定義的例外都是 ``WebRunnerException``，位於 ``je_web_runner.utils.exception.exceptions``。

.. code-block:: python

    from je_web_runner import get_webdriver_manager
    from je_web_runner.utils.exception.exceptions import WebRunnerException

    try:
        get_webdriver_manager("netscape")
    except WebRunnerException as error:
        print(error)

.. list-table::
   :header-rows: 1
   :widths: 42 58

   * - 例外
     - 拋出的時機
   * - ``WebRunnerException``
     - 基底類別
   * - ``WebRunnerExecuteException``
     - 動作、動作清單或執行引數無效，或 ``execute_one`` 執行的動作失敗
   * - ``WebRunnerAssertException``
     - 斷言不成立
   * - ``WebRunnerWebDriverNotFoundException``
     - 未知的瀏覽器名稱
   * - ``WebRunnerWebDriverIsNoneException``
     - 指令需要瀏覽器，但尚未啟動
   * - ``WebRunnerOptionsWrongTypeException``
     - 瀏覽器選項的型別錯誤
   * - ``WebRunnerArgumentWrongTypeException``
     - 瀏覽器引數不是文字
   * - ``WebRunnerAddCommandException``
     - 無法註冊指令
   * - ``WebRunnerJsonException``
     - 找不到 JSON 檔，或無法讀寫
   * - ``WebRunnerGenerateJsonReportException``
     - 沒有可產生報告的紀錄。它是 ``WebRunnerJsonException`` 的子類別。
   * - ``WebRunnerHTMLException``
     - 無法產生 HTML 報告
   * - ``XMLException``、``XMLTypeException``
     - 無法讀取 XML 文件，或來源類型未知
   * - ``CallbackExecutorException``
     - 回呼執行器收到未知的指令或引數模式

Selenium 與 Playwright 的錯誤會原樣傳出。``je_web_runner.utils`` 中的各函式庫有自己的例外，例如 ``HttpAssertionError``，名稱請見
:doc:`API 參考 <../api_reference/api_reference>`。

在動作檔中
----------

動作失敗時 ``execute_action`` 不會拋出例外，而是把錯誤文字存為該動作的結果。``execute_one`` 則拋出 ``WebRunnerExecuteException``，並以原始錯誤作為 ``__cause__``。
要在檔案中處理失敗，請使用 ``WR_try`` （:doc:`../action_executor/action_executor_doc`）。
