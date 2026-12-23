日誌檔
======

WebRunner 將警告與錯誤寫入 ``~/.je_web_runner/logs/WEBRunner.log``。

.. list-table::
   :header-rows: 1
   :widths: 34 66

   * - 環境變數
     - 作用
   * - ``WEBRUNNER_LOG_DIR``
     - 在這個目錄中寫入 ``WEBRunner.log``
   * - ``WEBRUNNER_LOG_PATH``
     - 寫入這個檔案，優先於 ``WEBRUNNER_LOG_DIR``。

請在 Python 啟動前設定。相對路徑從工作目錄算起。要關閉日誌檔，請將 ``WEBRUNNER_LOG_PATH`` 設為空裝置：``/dev/null``，在 Windows 上為 ``NUL``。

.. code-block:: text

    2026-12-22 12:00:00,000 | 4242 | je_web_runner | ERROR | WebDriverWrapper find_element failed: ...

各欄依序為時間、行程、logger、層級與訊息。

* 有內容要寫入時才會建立檔案，匯入 WebRunner 時不會。
* 多個行程可以寫入同一個檔案。
* 行程開啟大於 10 MB 的檔案時，舊檔會改名為 ``WEBRunner.log.1``。
* 無法開啟檔案時，WebRunner 警告一次，之後不寫檔案並繼續執行。
* 寫入日誌的動作，其中的密碼、權杖、Cookie 與 ``Authorization`` 標頭會換成 ``***MASKED***``，執行時印出的內容也一樣。``execute_action``
  回傳的結果不會改變。使用 ``${ENV.NAME}`` 可以讓祕密也不出現在動作檔中。

寫入自己的訊息
--------------

.. code-block:: python

    from je_web_runner import web_runner_logger

    web_runner_logger.warning("custom message")
