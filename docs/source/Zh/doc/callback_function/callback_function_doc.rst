回呼
====

``callback_executor`` 會執行一個指令，接著呼叫你的 Python 函式。

.. code-block:: python

    from je_web_runner import callback_executor

    def on_loaded():
        print("page loaded")

    callback_executor.callback_function(
        trigger_function_name="WR_to_url",
        callback_function=on_loaded,
        url="https://example.com",
    )

先以 ``url`` 執行 ``WR_to_url``，再呼叫 ``on_loaded``。回傳值是指令的回傳值，不是回呼函式的。

傳參數給回呼函式
----------------

.. code-block:: python

    def on_done(message):
        print(message)

    # 關鍵字參數（預設）
    callback_executor.callback_function(
        "WR_quit_all", on_done,
        callback_function_param={"message": "all browsers closed"},
    )

    # 位置參數
    callback_executor.callback_function(
        "WR_quit_all", on_done,
        callback_function_param=["all browsers closed"],
        callback_param_method="args",
    )

.. list-table::
   :header-rows: 1
   :widths: 30 22 48

   * - 參數
     - 型別
     - 說明
   * - ``trigger_function_name``
     - ``str``
     - 要執行的指令
   * - ``callback_function``
     - 可呼叫物件
     - 指令執行後呼叫
   * - ``callback_function_param``
     - ``dict``、``list`` 或 ``None``
     - 回呼函式的參數
   * - ``callback_param_method``
     - ``str``
     - ``"kwargs"`` （預設）或 ``"args"``
   * - ``**kwargs``
     -
     - 指令的參數

發生錯誤時
----------

回呼執行器不會拋出例外。指令不存在，或指令、回呼函式失敗時，它把錯誤印到 stderr 並回傳 ``None``。指令失敗後不會
呼叫回呼函式。要自己處理錯誤，請改用 ``execute_one``，再接著呼叫你的函式。

哪些指令可以當觸發指令
----------------------

回呼執行器有自己的指令表 ``callback_executor.event_dict``，內含核心的 Selenium 指令、所有 ``WR_pw_*`` 指令與報告
指令，但不含動作執行器的全部指令。其他指令可以改用 ``WR_execute_action`` 當觸發指令，它能執行任何動作清單。

允許的套件可以用 ``package_manager.add_package_to_callback_executor`` 加入
（:doc:`../package_manager/package_manager_doc`）。
