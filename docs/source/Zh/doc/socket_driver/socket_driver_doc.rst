TCP 伺服器
==========

TCP 伺服器會執行其他行程送來的動作清單。任何能開 socket 的語言都可以用這種方式操作 WebRunner。

啟動伺服器
----------

.. code-block:: python

    import threading

    from je_web_runner import start_web_runner_socket_server

    server = start_web_runner_socket_server(host="localhost", port=9941, auth_token="a-long-random-token")
    threading.Event().wait()     # 伺服器跑在 daemon 執行緒，所以要讓程式繼續執行

.. list-table::
   :header-rows: 1
   :widths: 25 20 55

   * - 參數
     - 預設值
     - 說明
   * - ``host``
     - ``"localhost"``
     - 監聽的位址
   * - ``port``
     - ``9941``
     - 監聽的埠號；``0`` 會挑一個空的，從 ``server.server_address`` 取得
   * - ``auth_token``
     - ``None``
     - 設定後，每個請求都必須帶上它
   * - ``certfile``、``keyfile``
     - ``None``
     - PEM 檔；兩個都給時使用 TLS

.. warning::

   能連到這個埠號的人就能執行任何指令，包括 JavaScript。請讓伺服器只聽 ``localhost``。若必須讓其他機器連線，
   請設定 ``auth_token`` 與 TLS。

從 Python 送出動作
------------------

.. code-block:: python

    import json
    import socket

    from je_web_runner import send_command

    actions = [
        ["WR_new_driver", {"webdriver_name": "chrome"}],
        ["WR_to_url", {"url": "https://example.com"}],
        ["WR_get_title"],
        ["WR_quit_all"],
    ]
    with socket.create_connection(("localhost", 9941)) as connection:
        reply = send_command(connection, json.dumps(actions), auth_token="a-long-random-token")
    print(reply.decode("utf-8"))

回覆中每個動作一行，內容是結果或錯誤的文字。``send_command`` 每條連線處理一個命令；``encode_frame`` 與
``read_frame`` 是組成它的兩個部分。

通訊協定
--------

請求由一行標頭與主體組成，標頭寫明主體的位元組數：

.. code-block:: text

    WRLEN <bytes>
    <body>

主體是 UTF-8 JSON 的動作清單。設定了 ``auth_token`` 時，前面要先放 token 與一個換行。回覆的格式相同。

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - 情況
     - 結果
   * - 沒有 token 或 token 錯誤
     - 回覆 ``unauthorized``，不執行任何動作
   * - 主體是 ``quit_server``
     - 伺服器停止
   * - 請求超過 8 MiB
     - 捨棄
   * - 用戶端 30 秒沒有送出資料
     - 關閉連線

為舊版寫的用戶端可以不加標頭，直接送 JSON。它們會收到每個結果加一個換行，最後是一行 ``Return_Data_Over_JE``。
新的用戶端請加上標頭：沒有標頭時，伺服器只能猜請求在哪裡結束。
