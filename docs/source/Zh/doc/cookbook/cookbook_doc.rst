範例
====

儲存庫的 ``examples/`` 目錄有可以直接執行的腳本與動作檔。請在儲存庫根目錄執行。

.. list-table::
   :header-rows: 1
   :widths: 38 62

   * - 檔案
     - 示範內容
   * - ``quick_smoke.json``
     - 簡短的動作檔
   * - ``intro/checkout.json``
     - 介紹影片中的商店測試，頁面是 ``intro/shop.html``
   * - ``flow/suite.json``
     - 變數、區塊、``setup`` 與 ``teardown``，以及呼叫 ``flow/steps/`` 中的檔案
   * - ``google_search.py``
     - 關閉 cookie 橫幅並讀取搜尋結果
   * - ``form_submit.py``
     - 自動填寫表單，並比較前後的瀏覽器狀態
   * - ``smart_wait_demo.py``
     - 等待單頁應用程式，並量測記憶體成長
   * - ``counting_stars.py``、``rescue_me.py`` （以及 ``.json``）
     - 開啟影音網站並播放歌曲
   * - ``fanout_demo.py``
     - 不使用瀏覽器，平行執行 HTTP 檢查
   * - ``pii_redact_demo.py``
     - 不使用瀏覽器，找出並移除文字中的個人資料
   * - ``agent_form.json``、``agent_search.json``、``agent_iframe.json``
     - 本地代理的任務，頁面在 ``agent_demo/`` （:doc:`../integrations/local_agent_doc`）
   * - ``managed_readonly_review.py``
     - 轉為唯讀的受管理瀏覽器工作階段
   * - ``ci/webrunner-shards.yml``
     - 使用分片並合併報告的 GitHub Actions 工作流程（:doc:`../ci/ci_doc`）
   * - ``issue-worker.example.json``、``issue-worker-browser.example.json``
     - Issue worker 的設定（:doc:`../integrations/issue_worker_doc`）

開啟公開網站的腳本，可能會因網站改版而失效。

要執行介紹影片中的測試，先在一個終端機提供頁面：

.. code-block:: bash

    python -m http.server 8000 --bind 127.0.0.1 --directory examples/intro

再於另一個終端機執行檔案。第二個指令會加上運費，所以總額的檢查會失敗：

.. code-block:: bash

    webrunner -e examples/intro/checkout.json --report checkout
    webrunner -e examples/intro/checkout.json --report checkout --var "shop=http://127.0.0.1:8000/shop.html?fee=2"

依主題使用函式庫
----------------

``je_web_runner.api`` 將輔助函式庫依主題分組，不需要知道每個函式庫的位置：

.. code-block:: python

    from je_web_runner.api import networking, quality, security

主題清單請見 :doc:`../api_reference/api_reference`。
