依主題整理的函式庫
==================

``je_web_runner.api`` 將 ``je_web_runner.utils`` 的輔助函式庫依主題分組。核心引擎以外的每個函式庫都只屬於一個主題。可以從主題匯入，也可以直接從函式庫匯入。

函式的參考頁由原始碼產生，中英文手冊共用同一份：

* :doc:`各主題的函式與類別 <../../../Eng/doc/api_reference/api_reference>`
* :doc:`核心 API <../../../API/api_index>`

.. list-table::
   :header-rows: 1
   :widths: 36 64

   * - 主題
     - 內容
   * - ``accessibility_i18n``
     - 無障礙、多語系與視覺檢查
   * - ``ai``
     - 語言模型輔助，以及對語言模型功能的檢查
   * - ``api_testing``
     - HTTP、驗證、GraphQL、gRPC、API 合約與 HAR
   * - ``audit``
     - 標頭、cookie、CORS、XSS、TLS、機密與個人資料的稽核
   * - ``authoring``
     - 排版、範本、linter 與後端轉換
   * - ``debugging``
     - 跨瀏覽器比較、pull request 留言與擴充功能測試
   * - ``diagnostics``
     - 追蹤、後端日誌與主控台錯誤
   * - ``frontend``
     - 裝置、地點、分頁、shadow DOM、Storybook 與視覺審查
   * - ``governance``
     - 不穩定的測試、隔離、負責人、風險與合併規則
   * - ``infra``
     - 驅動程式版本、Kubernetes、pipeline、監控與專案設定
   * - ``messaging``
     - 郵件、推播、一次性驗證碼、webhook 與訊息佇列
   * - ``mobile``
     - Appium 手勢
   * - ``mobile_pwa``
     - 觸控手勢、viewport、虛擬鍵盤與下拉重新整理
   * - ``networking``
     - API 模擬、合約、GraphQL 與 HAR 重播
   * - ``observability``
     - 時間軸、失敗包、記憶體、trace 與 OpenTelemetry
   * - ``orchestration``
     - 多使用者、功能旗標、資料驅動、資料庫與非同步執行
   * - ``performance``
     - Core Web Vitals、Lighthouse、檔案大小與負載測試
   * - ``platform``
     - CDP、BiDi、設定檔、Grid 與桌面控制
   * - ``quality``
     - 無障礙與效能的趨勢、失敗分組
   * - ``reliability``
     - 重試、智慧等待、限流與瀏覽器池
   * - ``security``
     - 個人資料、授權、CSP、cookie 同意與標頭修改
   * - ``test_data``
     - 資料庫資料、快照與表單填寫
   * - ``tooling``
     - 錄製器、schema、指令文件、POM 與儀表板
   * - ``web_platform``
     - 瀏覽器 API 的斷言與模擬
