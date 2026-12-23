依主題整理的檢查與模擬工具
==========================

WebRunner 內含許多小型函式庫。每一個只檢查或取代一件事，需要時再匯入。本頁列出沒有獨立章節的函式庫。

函式可從各表格標示的主題匯入。多個函式庫使用相同名稱時，主題會在前面加上函式庫名稱，例如
``notifications_audit_parse_log``。也可以像下方範例，從 ``je_web_runner.utils`` 中該函式庫套件內的模組匯入。

大多數函式庫也有動作檔指令，名稱以函式庫名稱開頭，例如 ``WR_notifications_audit_install``。全部列在
``docs/reference/command_reference.md``。

.. contents:: 本頁內容
   :local:
   :depth: 1

使用方式
--------

許多函式庫分三步使用：在頁面放入指令碼、操作頁面，最後讀取並檢查指令碼記錄的內容。

.. code-block:: python

    from je_web_runner import get_webdriver_manager
    from je_web_runner.utils.notifications_audit.audit import (
        HARVEST_SCRIPT, assert_no_prompt_without_gesture, build_install_script, parse_log,
    )

    wrapper = get_webdriver_manager("chrome").webdriver_wrapper
    wrapper.add_script_to_evaluate_on_new_document(build_install_script())
    wrapper.to_url("https://example.com")

    log = parse_log(wrapper.execute_script(HARVEST_SCRIPT))
    assert_no_prompt_without_gesture(log)

解析與檢查的函式不需要瀏覽器，可用於任何來源的資料。

檢查失敗時會拋出該函式庫自己的例外，它們都是 ``WebRunnerException`` 的子類別。

瀏覽器功能
----------

從 ``je_web_runner.api.web_platform`` 匯入。

.. list-table::
   :header-rows: 1
   :widths: 32 68

   * - 函式庫
     - 用途
   * - ``websocket_assert``
     - 記錄 WebSocket 訊息，檢查數量、內容、JSON 結構與回覆
   * - ``sse_assert``
     - 讀取 Server-Sent Events 串流，檢查數量、資料與遞增的 id
   * - ``webtransport_assert``
     - 記錄 WebTransport 的資料包與串流
   * - ``webrtc_assert``
     - 檢查 WebRTC 連線的狀態、媒體軌與封包遺失率
   * - ``indexed_db_explorer``
     - 讀取 IndexedDB 資料庫，檢查 store 與紀錄，並比較兩個狀態
   * - ``storage_buckets``
     - 檢查 Storage Buckets 是否互相隔離並持久保存
   * - ``cookie_store_api``
     - 透過 ``cookieStore`` 讀取 cookie 與變更事件
   * - ``file_system_access``
     - 取代檔案選擇器，並記錄頁面寫入的內容
   * - ``cross_tab_sync``
     - 檢查一個分頁的變更是否傳到其他分頁
   * - ``web_locks``
     - 檢查多個分頁如何共用 Web Lock
   * - ``notifications_audit``
     - 檢查頁面何時要求通知權限，以及顯示了什麼
   * - ``web_push_assert``
     - 檢查推播訂閱與它顯示的通知
   * - ``background_sync_assert``
     - 檢查 Background Sync 的註冊、重試與最後機會
   * - ``speculation_rules``
     - 檢查哪些頁面被預先擷取或預先算繪，且沒有重複執行
   * - ``popover_assert``
     - 檢查 ``<dialog>`` 與 popover 的開啟和關閉
   * - ``view_transitions``
     - 檢查 view transition 的時間與版面位移
   * - ``wake_lock_assert``
     - 找出沒有釋放或沒有重新取得的 wake lock
   * - ``pip_assert``
     - 檢查子母畫面的進入、離開與大小
   * - ``web_share_assert``
     - 記錄 ``navigator.share`` 呼叫，並檢查替代方式
   * - ``compression_streams``
     - 檢查壓縮後的資料能完整還原，以及壓縮比
   * - ``compute_pressure``
     - 送出假的負載狀態，檢查頁面的反應
   * - ``time_freezer``
     - 凍結或放慢頁面的時鐘
   * - ``speech_api_assert``
     - 取代語音輸出與辨識，檢查說了什麼
   * - ``webgpu_pixel_verify``
     - 讀取 WebGPU 畫布的像素並比較
   * - ``webcodecs_assert``
     - 檢查 WebCodecs 區塊的編碼、尺寸、關鍵影格與影格率
   * - ``webhid_mock``
     - 假的 WebHID 裝置
   * - ``webusb_mock``
     - 假的 WebUSB 裝置
   * - ``webserial_mock``
     - 假的 Web Serial 連接埠
   * - ``webauthn_mock``
     - 為 ``navigator.credentials`` 提供固定的通行金鑰回應
   * - ``credential_management``
     - 假的已存密碼與聯合登入
   * - ``payment_request_assert``
     - 假的付款畫面，檢查金額、幣別與完成狀態
   * - ``three_d_secure_flow``
     - 檢查 3-D Secure 付款的各種流程

安全與隱私檢查
--------------

從 ``je_web_runner.api.audit`` 匯入。

.. list-table::
   :header-rows: 1
   :widths: 32 68

   * - 函式庫
     - 用途
   * - ``mixed_content_audit``
     - 找出 HTTPS 頁面上的 HTTP 資源
   * - ``clickjacking_audit``
     - 檢查其他網站能否以框架嵌入頁面
   * - ``open_redirect_detector``
     - 以其他主機的位址測試轉址參數
   * - ``sri_verify``
     - 檢查指令碼與樣式的 ``integrity`` 雜湊
   * - ``coop_coep_audit``
     - 檢查 ``crossOriginIsolated`` 需要的標頭
   * - ``cors_matrix``
     - 以多個來源測試 CORS 請求
   * - ``csp_violation_parser``
     - 讀取 CSP 違規報告
   * - ``hsts_preload_audit``
     - 檢查 HSTS 是否符合預載清單的規則
   * - ``tls_cipher_audit``
     - 檢查伺服器的 TLS 版本、加密套件與憑證
   * - ``cookie_scope_abuse``
     - 找出範圍過大或缺少旗標的工作階段 cookie
   * - ``cookie_chips_audit``
     - 檢查分區的第三方 cookie
   * - ``dom_xss_taint``
     - 追蹤頁面輸入是否流向危險的 DOM 呼叫
   * - ``oauth_pkce_replay``
     - 檢查用過的 OAuth state 或 PKCE verifier 會被拒絕
   * - ``token_leak_detector``
     - 在 HAR 檔、日誌與回應中找出權杖與金鑰
   * - ``consent_audit``
     - 找出同意前或拒絕後設定的 cookie
   * - ``pii_in_screenshot``
     - 找出截圖中的個人資料
   * - ``sbom_diff``
     - 比較兩份 CycloneDX SBOM
   * - ``webhook_signature_verify``
     - 檢查 GitHub、Stripe、Slack 與一般 webhook 的簽章

效能
----

從 ``je_web_runner.api.performance`` 匯入。

.. list-table::
   :header-rows: 1
   :widths: 32 68

   * - 函式庫
     - 用途
   * - ``inp_tracker``
     - 量測 Interaction to Next Paint
   * - ``long_animation_frame``
     - 找出緩慢的動畫影格與造成它們的指令碼
   * - ``hydration_check``
     - 找出伺服器與用戶端 HTML 的差異
   * - ``hydration_streaming``
     - 檢查串流頁面各部分的到達時間
   * - ``bundle_budget``
     - 限制指令碼、樣式、圖片與字型的大小
   * - ``bundle_diff_pr``
     - 比較兩次建置的檔案大小
   * - ``third_party_budget``
     - 限制第三方的請求數、大小與阻塞時間
   * - ``third_party_block_test``
     - 檢查封鎖某個第三方後頁面仍可使用
   * - ``lcp_image_audit``
     - 檢查最大的圖片是否提早載入
   * - ``font_loading_strategy``
     - 檢查字型的載入方式與載入前的顯示
   * - ``resource_hints_audit``
     - 找出未使用或錯誤的 ``preload`` 與 ``preconnect`` 提示
   * - ``critical_css_audit``
     - 檢查行內 CSS 與阻擋算繪的樣式表
   * - ``lighthouse_regression``
     - 將 Lighthouse 分數與基準比較
   * - ``memory_pressure_emulate``
     - 在記憶體不足或 CPU 緩慢的情況下執行

API 測試
--------

從 ``je_web_runner.api.api_testing`` 匯入。

.. list-table::
   :header-rows: 1
   :widths: 32 68

   * - 函式庫
     - 用途
   * - ``graphql_n_plus_1``
     - 找出 GraphQL 請求背後的 N+1 查詢
   * - ``grpc_tester``
     - 記錄 gRPC 呼叫，讀寫 gRPC-Web 訊息
   * - ``grpc_streaming_assert``
     - 檢查 gRPC 串流的訊息
   * - ``idempotency_check``
     - 將同一請求送出兩次並比較結果
   * - ``pagination_audit``
     - 讀完所有分頁，找出重複、迴圈與錯誤的排序
   * - ``rate_limit_assert``
     - 檢查 429 回應與流量限制標頭
   * - ``openapi_drift``
     - 將運作中的 API 與它的 OpenAPI 描述比較
   * - ``openapi_to_e2e``
     - 從 OpenAPI 描述產生動作檔
   * - ``har_to_openapi``
     - 從 HAR 檔草擬 OpenAPI 描述
   * - ``api_version_compat``
     - 檢查舊用戶端能否繼續使用新伺服器

郵件、推播與訊息
----------------

從 ``je_web_runner.api.messaging`` 匯入。

.. list-table::
   :header-rows: 1
   :widths: 32 68

   * - 函式庫
     - 用途
   * - ``email_render``
     - 取得測試郵件並拍下畫面
   * - ``email_deliverability``
     - 檢查 SPF、DKIM、DMARC 與取消訂閱標頭
   * - ``inbox_render_outlook``
     - 找出 Outlook、Gmail 或 Apple Mail 無法顯示的 HTML
   * - ``push_delivery``
     - 檢查 FCM 與 APNs 訊息的大小與欄位
   * - ``otp_interceptor``
     - 等待以郵件或簡訊寄來的一次性驗證碼
   * - ``webhook_receiver``
     - 測試期間接收 webhook 的本機伺服器
   * - ``mq_assert``
     - 檢查發佈到佇列的訊息
   * - ``slack_digest``
     - 為 Slack 或 Teams 製作摘要

無障礙與多語系
--------------

從 ``je_web_runner.api.accessibility_i18n`` 匯入。

.. list-table::
   :header-rows: 1
   :widths: 32 68

   * - 函式庫
     - 用途
   * - ``screen_reader_runner``
     - 以螢幕閱讀器的順序讀出頁面，找出沒有名稱的元素
   * - ``wcag22_touch_target``
     - 找出太小的點擊目標（WCAG 2.2 的 2.5.8）
   * - ``forced_colors_mode``
     - 檢查深色模式、減少動態效果與強制色彩
   * - ``rtl_layout_verify``
     - 檢查由右至左的版面
   * - ``pseudo_localization``
     - 找出沒有做成可翻譯的文字
   * - ``number_currency_locale``
     - 檢查數字、貨幣與日期格式
   * - ``dst_boundary_test``
     - 找出日光節約時間切換時缺少或重複的時刻
   * - ``ocr_assert``
     - 檢查圖片與畫布中的文字
   * - ``visual_ai``
     - 以感知雜湊比較圖片

行動網頁
--------

從 ``je_web_runner.api.mobile_pwa`` 匯入。

.. list-table::
   :header-rows: 1
   :widths: 32 68

   * - 函式庫
     - 用途
   * - ``touch_gesture``
     - 產生點擊、滑動、縮放與長按手勢
   * - ``viewport_audit``
     - 檢查 viewport 標籤、安全區域與縮放
   * - ``virtual_keyboard``
     - 檢查取得焦點的欄位不會被鍵盤遮住
   * - ``pull_to_refresh``
     - 檢查下拉重新整理的處理

語言模型
--------

從 ``je_web_runner.api.ai`` 匯入。

.. list-table::
   :header-rows: 1
   :widths: 32 68

   * - 函式庫
     - 用途
   * - ``rag_grounding_assert``
     - 檢查回答是否有來源支持
   * - ``hallucination_probe``
     - 詢問已知答案的問題，統計錯誤次數
   * - ``tool_call_assert``
     - 檢查工具呼叫的名稱、順序與引數
   * - ``streaming_chat_assert``
     - 檢查串流回答的首字時間與間隔
   * - ``prompt_injection_scanner``
     - 嘗試已知的攻擊提示，並檢查是否洩漏
   * - ``prompt_drift_monitor``
     - 將回答與儲存的基準比較
   * - ``llm_token_cost_tracker``
     - 計算每個測試的 token 數與費用
   * - ``multimodal_qa``
     - 向視覺模型詢問截圖內容
   * - ``failure_triage``
     - 詢問失敗的可能原因與證據
   * - ``failure_narrator``
     - 以一般文字描述失敗
   * - ``failure_auto_tag``
     - 為失敗加上標籤：逾時、定位器、指令碼錯誤
   * - ``locator_hardener``
     - 找出脆弱的定位器並詢問更好的寫法
   * - ``test_auto_repair``
     - 依失敗與程式變更提出修正建議
   * - ``edge_case_generator``
     - 為測試提出特殊情況的變化
   * - ``story_to_actions``
     - 從使用者故事草擬動作檔
   * - ``exploratory_ai``
     - 逐步探索頁面並收集錯誤
   * - ``test_self_describe``
     - 以 Given / When / Then 描述動作檔
   * - ``test_dedup_ai``
     - 找出做同一件事的測試
   * - ``walkthrough_docs``
     - 從執行紀錄產生逐步說明
   * - ``pr_title_generator``
     - 為 pull request 建議標題

管理測試套件
------------

從 ``je_web_runner.api.governance`` 匯入。

.. list-table::
   :header-rows: 1
   :widths: 32 68

   * - 函式庫
     - 用途
   * - ``flake_detector``
     - 為不穩定的測試評分並隔離
   * - ``quarantine_age_report``
     - 顯示測試被隔離了多久
   * - ``flakiness_graveyard``
     - 保存測試被隔離、恢復與移除的歷史
   * - ``bug_repro_stability``
     - 重複執行失敗，觀察發生的頻率
   * - ``git_bisect_flake``
     - 找出讓測試失敗的 commit
   * - ``repro_minimizer``
     - 將失敗的動作清單縮減到必要步驟
   * - ``mutation_testing``
     - 故意修改測試，看它能否發現
   * - ``failure_cluster_dbscan``
     - 將相似的失敗訊息分組
   * - ``pr_risk_score``
     - 為 pull request 的風險評 0 到 100 分
   * - ``pre_merge_gate_dsl``
     - 決定變更能否合併的規則
   * - ``commit_msg_trigger``
     - 從 commit 訊息讀取 ``[skip ci]`` 之類的指示
   * - ``test_scheduler``
     - 在時間限制內挑選最有用的測試
   * - ``test_roi_scorer``
     - 比較測試的發現與成本
   * - ``test_cost_estimator``
     - 估算機器時間、費用與 CO₂
   * - ``sla_tracker``
     - 統計多少次執行準時完成
   * - ``test_debt_dashboard``
     - 列出被跳過的測試與未完成的註記
   * - ``test_owners_map``
     - 依 ``CODEOWNERS`` 找出測試的負責人
   * - ``test_blame_owner``
     - 同上，找不到時改用 Git 歷史
   * - ``test_categorizer``
     - 依測試使用的指令加上標籤
   * - ``test_naming_lint``
     - 檢查測試名稱
   * - ``test_dup_dry``
     - 找出動作檔中重複的步驟
   * - ``action_refactor_suggester``
     - 對動作檔提出改善建議
   * - ``snapshot_diff_approval``
     - 接受或拒絕有變更的快照

執行與隔離測試
--------------

從 ``je_web_runner.api.orchestration`` 匯入。

.. list-table::
   :header-rows: 1
   :widths: 32 68

   * - 函式庫
     - 用途
   * - ``persona_runner``
     - 以多種使用者身分執行相同的測試
   * - ``flag_matrix``
     - 執行功能旗標的各種組合
   * - ``chaos_hooks``
     - 在測試中途離線、降速或重新載入
   * - ``db_snapshot``
     - 在每個測試後復原資料庫變更

尋找原因
--------

從 ``je_web_runner.api.diagnostics`` 匯入。

.. list-table::
   :header-rows: 1
   :widths: 32 68

   * - 函式庫
     - 用途
   * - ``otel_bridge``
     - 在瀏覽器的每個請求加上追蹤 id
   * - ``backend_log_correlator``
     - 取得某個追蹤 id 的伺服器日誌
   * - ``console_error_budget``
     - 限制主控台中的 JavaScript 錯誤

瀏覽器與檔案
------------

從 ``je_web_runner.api.platform`` 匯入。

.. list-table::
   :header-rows: 1
   :widths: 32 68

   * - 函式庫
     - 用途
   * - ``chrome_profile``
     - 使用 Chrome 使用者設定檔的副本
   * - ``download_verify``
     - 檢查下載的 PDF、CSV、Excel 與 JSON 檔
   * - ``locator_health``
     - 為專案中的所有定位器評分

工具
----

從 ``je_web_runner.api.tooling`` 匯入。

.. list-table::
   :header-rows: 1
   :widths: 32 68

   * - 函式庫
     - 用途
   * - ``live_dashboard``
     - 在一個頁面顯示執行結果、不穩定的測試與定位器
   * - ``session_to_test``
     - 將錄下的使用者操作轉成動作檔

另請參閱
--------

* :doc:`../api_reference/api_reference` 有各函式庫的函式。
* 儲存庫中的 ``docs/reference/utils_index.md`` 列出所有函式庫，包括有獨立章節的。
