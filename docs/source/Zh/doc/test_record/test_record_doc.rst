測試紀錄
========

測試紀錄是一次執行的步驟清單，所有報告都由它產生。

紀錄預設是關閉的。命令列的 ``--report`` 會開啟它；其他情況要在想列入報告的動作之前自己開啟：

.. code-block:: python

    from je_web_runner import test_record_instance

    test_record_instance.set_record_enable(True)
    # ... 執行動作 ...
    for record in test_record_instance.test_record_list:
        print(record["function_name"], record["program_exception"])

    test_record_instance.clean_record()

在動作檔中：

.. code-block:: json

    [["WR_set_record_enable", {"set_enable": true}]]

會記錄什麼
----------

Selenium 與 Playwright 包裝器的每次呼叫都會記錄，不論來自動作檔或 Python；非同步執行的每個指令也會記錄。

動作檔中沒有這類呼叫的指令，會以自己的名稱記錄：``WR_assert_var``、``WR_fail``、HTTP 與資料庫指令、函式庫稽核，以及
不存在的指令名稱。``WR_assert_title`` 會記錄讀取標題的那次呼叫；標題不符時，另外記錄一筆失敗的 ``WR_assert_title``。
開關紀錄或產生報告的指令不是步驟，不會記錄。

被跳過的動作不會記錄。由 ``WR_try`` 或重試處理掉的失敗算作通過。

以自己的名稱記錄的指令，若引數含有憑證，值會被遮罩。包裝器呼叫的引數則照原樣記錄，因此請勿公開輸入過密碼的執行報告。

一筆紀錄的內容
--------------

.. code-block:: python

    {
        "function_name": "webdriver wrapper to_url",
        "local_param": {"url": "https://example.com"},
        "time": "2026-12-22 12:00:00",
        "program_exception": "None",
    }

.. list-table::
   :header-rows: 1
   :widths: 28 72

   * - 欄位
     - 說明
   * - ``function_name``
     - 執行的包裝器與方法，例如 ``webdriver wrapper to_url``
   * - ``local_param``
     - 參數
   * - ``time``
     - 完成時間
   * - ``program_exception``
     - 錯誤的文字；通過時是文字 ``"None"``
   * - ``handled_exception``
     - 只在測試自己處理了失敗時出現，例如有 ``on_error`` 的 ``WR_try``。這種紀錄算通過。

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - ``test_record_instance`` 的成員
     - 用途
   * - ``set_record_enable(set_enable=True)``
     - 開啟或關閉紀錄
   * - ``test_record_list``
     - 目前的紀錄
   * - ``clean_record()``
     - 清除所有紀錄
   * - ``init_record``
     - 紀錄是否開啟
