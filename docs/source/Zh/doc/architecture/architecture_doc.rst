WebRunner 的運作方式
====================

動作不論來自檔案、命令列、Python、TCP 伺服器或 MCP 用戶端，都經過同一個執行器。執行器在表格中查出指令名稱，再呼叫對應的函式。

.. mermaid::

   flowchart LR
     subgraph Input["輸入"]
       FILE["動作檔"]
       PY["Python"]
       TCP["TCP 伺服器"]
       MCP["MCP 伺服器"]
     end
     EXE["執行器<br/>event_dict"]
     subgraph Backends["後端"]
       SEL["Selenium"]
       PW["Playwright"]
       APM["Appium"]
       LIB["函式庫<br/>HTTP、資料庫、稽核"]
     end
     REC["測試紀錄"]
     OUT["報告、儀表板、<br/>通知"]
     FILE --> EXE
     PY --> EXE
     TCP --> EXE
     MCP --> EXE
     EXE --> SEL
     EXE --> PW
     EXE --> APM
     EXE --> LIB
     SEL --> REC
     PW --> REC
     APM --> REC
     REC --> OUT

一個動作的執行過程
------------------

.. mermaid::

   flowchart LR
     IN["動作"] --> GATE["指令閘門"]
     GATE --> VAR["替換 ${name}"]
     VAR --> CALL["呼叫函式"]
     CALL -- 成功 --> REC["保存結果"]
     CALL -- 失敗 --> RETRY{"還能重試？"}
     RETRY -- 是 --> CALL
     RETRY -- 否 --> DIAG["截圖、失敗包、trace"]
     DIAG --> REC

1. 閘門拒絕主程式關閉的指令，例如執行指令碼。
2. 替換引數中的 ``${name}`` 之類的佔位符。指令名稱不會被替換。
3. 呼叫函式。失敗時，如果設定了重試，就再次呼叫。
4. 保存結果或錯誤。對瀏覽器的呼叫也會加入測試紀錄，報告就是由它產生的。失敗後，執行器會寫出已啟用的截圖、失敗包或 trace。
5. 執行下一個動作，除非啟用了 fail-fast。

指令名稱
--------

從指令的前綴可以看出它操作什麼：

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - 前綴
     - 操作對象
   * - ``WR_``
     - Selenium，或完全不使用瀏覽器
   * - ``WR_element_``
     - Selenium 的目前元素
   * - ``WR_pw_``
     - Playwright
   * - ``WR_apw_``
     - 非同步執行中的 Playwright
   * - ``WR_appium_``
     - Appium
   * - ``WR_http_``、``WR_db_``
     - HTTP 請求與資料庫
   * - ``WR_ac_``
     - 透過 AutoControl 操作桌面
   * - ``WR_<library>_``
     - 輔助函式庫，作用於目前開啟的瀏覽器

程式碼的位置
------------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - 路徑
     - 內容
   * - ``je_web_runner/__init__.py``
     - 公開的名稱
   * - ``je_web_runner/webdriver/``、``element/``、``manager/``
     - Selenium 與 Playwright 的包裝器
   * - ``je_web_runner/utils/executor/``
     - 執行器與指令表
   * - ``je_web_runner/utils/<library>/``
     - 每個輔助函式庫一個目錄
   * - ``je_web_runner/api/``
     - 依主題分組的函式庫
   * - ``je_web_runner/mcp_server/``、``action_lsp/``
     - MCP 伺服器與語言伺服器

儲存庫中的 ``docs/reference/utils_index.md`` 以一行說明每個函式庫。根目錄的 ``architecture.md`` 說明擴充點，以及與其他專案的約定。
