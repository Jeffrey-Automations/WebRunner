品質與安全
==========

本頁說明對頁面的檢查，以及對測試本身的檢查。更多稽核工具請見 :doc:`../specialized_modules/specialized_modules_doc`。函式名稱都相對於
``je_web_runner.utils``。

檢查動作檔
----------

``webrunner --lint PATH`` （``WR_lint_action``）會回報：

.. list-table::
   :header-rows: 1
   :widths: 34 66

   * - 規則
     - 問題
   * - ``unknown_command``
     - 指令不存在
   * - ``unknown_argument``、``missing_argument``、``too_many_arguments``
     - 引數與指令不符
   * - ``legacy_name``
     - 指令已有新名稱，``webrunner --migrate PATH`` 會改寫
   * - ``block_shape``
     - 區塊不是動作清單
   * - ``while_without_limit``
     - ``WR_while`` 沒有 ``max_iterations``
   * - ``undefined_variable``
     - 檔案中沒有動作設定這個變數。這只是提示，因為呼叫者可能會設定。

它也會回報寫死的網址、看起來危險的指令碼、缺少的標籤與重複的動作。區塊、``setup`` 與 ``teardown`` 中的動作也會檢查。

.. list-table::
   :header-rows: 1
   :widths: 46 54

   * - 函式
     - 用途
   * - ``secrets_scanner.scanner.scan_action_file(path)`` （``WR_scan_secrets_file``）
     - 找出寫在動作檔中的密碼與權杖
   * - ``linter.locator_strength.score_locator(strategy, value)``
     - 為定位器評 0 到 100 分

執行別人寫的檔案
----------------

.. code-block:: python

    from je_web_runner.utils.executor.action_executor import executor

    executor.set_allow_arbitrary_script(False)     # 拒絕 JavaScript 與原始 CDP 指令

套件預設就會被拒絕（:doc:`../package_manager/package_manager_doc`）。要拒絕更多指令，請在
``with executor.restricted({"WR_http_get"}):`` 中執行檔案。

無障礙
------

.. code-block:: python

    from je_web_runner import load_axe_source, selenium_run_audit, summarise_violations

    result = selenium_run_audit(load_axe_source("axe.min.js"))
    print(summarise_violations(result))

WebRunner 不包含 axe-core，請自行下載 ``axe.min.js``。對應的指令為 ``WR_a11y_load_axe``、``WR_a11y_run_audit``、``WR_pw_a11y_run_audit`` 與
``WR_a11y_summarise``。

要接受已知的違規，只在出現新違規時失敗，請使用 ``accessibility.a11y_diff.diff_violations(baseline, current)`` 與 ``assert_no_regressions(diff)``。

效能
----

``WR_assert_web_vitals`` 在任一後端檢查目前頁面的 LCP、CLS、INP 與 FCP。沒有傳入 ``budgets`` 時，上限為 Google 定義的「良好」值。失敗訊息會指出指標、評等與造成的原因。

.. code-block:: json

    [
      ["WR_to_url", {"url": "https://example.com"}],
      ["WR_assert_web_vitals", {"budgets": {"lcp": 2500, "cls": 0.1}}]
    ]

.. list-table::
   :header-rows: 1
   :widths: 46 54

   * - 函式
     - 用途
   * - ``lighthouse.lighthouse_runner.run_lighthouse(url)``、``assert_scores(result, thresholds)``
     - 取得 ``lighthouse`` 程式的分數，該程式必須已安裝（``npm install -g lighthouse``）。只會啟動這個程式，也會拒絕載入其他程式碼的選項
   * - ``perf_metrics.budgets.load_budgets(source)``、``evaluate_metrics``、``assert_within_budget``
     - 為每個路由設定預算
   * - ``WR_throttle``、``WR_pw_throttle``
     - 降低網路速度：``slow_3g``、``offline`` 與其他預設集。只支援 Chromium。

比較截圖與文字
--------------

.. code-block:: json

    [
      ["WR_capture", {"name": "result", "action":
        ["WR_visual_compare", {"baseline_path": "baseline/home.png", "diff_path": "diff/home.png"}]}],
      ["WR_assert_var", {"var": "result.match", "op": "truthy"}]
    ]

先用 ``WR_visual_capture_baseline`` 建立一次基準圖。``WR_visual_compare`` 本身不會失敗：它回傳圖片是否相同、不同的像素數與差異圖的路徑，所以請像上面一樣檢查結果。
``visual_review.review_server.VisualReviewServer(baseline_dir, current_dir).start()`` 會開啟一個本機頁面，並排顯示兩張圖片，讓你接受新的圖片。它只回應以 IP 位址、
``localhost``、本機名稱或自己的 ``host`` 發出的請求，其他請求以 403 拒絕。要用其他名稱開啟時，請傳入 ``host``。

.. image:: ../../../_static/intro/visual_review.png
   :alt: 審查頁面：一張有差異的圖片與接受按鈕，以及一張相符的圖片
   :width: 100%

``WR_match_snapshot`` 與 ``WR_update_snapshot`` 對文字做同樣的事，有變更時會顯示差異。

安全與隱私
----------

.. list-table::
   :header-rows: 1
   :widths: 46 54

   * - 函式
     - 用途
   * - ``security_headers.headers_audit.audit_url(url)`` （``WR_audit_security_headers_url``）
     - 找出缺少或過弱的 HTTP 安全標頭
   * - ``header_tampering.tamper.HeaderTampering()``
     - 在 Playwright 頁面設定或移除請求標頭
   * - ``pii_scanner.scanner.scan_text(text)``、``assert_no_pii``、``redact_text``
     - 找出或移除電子郵件、電話、卡號、證號與 IP 位址
   * - ``license_scanner.scanner.scan_text(text)``、``assert_allowed_licenses``
     - 找出 JavaScript 套件中標示的授權
   * - ``cookie_consent.consent.ConsentDismisser().dismiss(driver)`` （``WR_dismiss_cookie_consent``）
     - 接受常見的 cookie 橫幅，避免遮住頁面

請只測試你獲准測試的網站。
