繁體中文手冊
============

讀完前兩章就能撰寫並執行測試，其餘章節供查閱。

.. raw:: html

    <video controls preload="none" width="100%" poster="../_static/intro/poster_zh-TW.png" aria-label="WebRunner 介紹">
      <source src="../_static/intro/intro_zh-TW.mp4" type="video/mp4">
    </video>

影片長 70 秒，有字幕、沒有聲音。其中的測試與頁面在 ``examples/intro/`` （:doc:`doc/cookbook/cookbook_doc`）。

.. contents:: 章節
   :local:
   :depth: 1

.. _zh-getting-started:

第 1 章：入門
-------------

安裝 WebRunner、執行第一個測試，並了解各部分如何配合。

.. toctree::
    :maxdepth: 2
    :caption: 入門

    doc/installation/installation_doc.rst
    doc/quick_start/quick_start_doc.rst
    doc/create_project/create_project_doc.rst
    doc/architecture/architecture_doc.rst

.. _zh-actions:

第 2 章：動作檔
---------------

JSON 動作語言、斷言、回呼、測試紀錄，以及加入自己的指令。

.. toctree::
    :maxdepth: 2
    :caption: 動作檔

    doc/action_executor/action_executor_doc.rst
    doc/assertion/assertion_doc.rst
    doc/callback_function/callback_function_doc.rst
    doc/test_record/test_record_doc.rst
    doc/package_manager/package_manager_doc.rst

.. _zh-running:

第 3 章：執行測試
-----------------

命令列、CI、平行與分片執行，以及 TCP 伺服器。

.. toctree::
    :maxdepth: 2
    :caption: 執行測試

    doc/cli/cli_doc.rst
    doc/ci/ci_doc.rst
    doc/orchestration/orchestration_doc.rst
    doc/socket_driver/socket_driver_doc.rst

.. _zh-reporting:

第 4 章：報告與診斷
-------------------

執行後寫出什麼，以及如何找出失敗的原因。

.. toctree::
    :maxdepth: 2
    :caption: 報告與診斷

    doc/generate_report/generate_report_doc.rst
    doc/observability/observability_doc.rst
    doc/logging/logging_doc.rst
    doc/exception/exception_doc.rst

.. _zh-core-wrappers:

第 5 章：Python 包裝器
----------------------

以 Python 撰寫測試時使用的 Selenium 包裝器。

.. toctree::
    :maxdepth: 2
    :caption: Python 包裝器

    doc/webdriver_manager/webdriver_manager_doc.rst
    doc/webdriver_wrapper/webdriver_wrapper_doc.rst
    doc/webdriver_options/webdriver_options_doc.rst
    doc/web_element/web_element_doc.rst
    doc/test_object/test_object_doc.rst

.. _zh-backends:

第 6 章：瀏覽器後端
-------------------

Selenium 與 Playwright 的比較、行動裝置，以及瀏覽器內部功能。

.. toctree::
    :maxdepth: 2
    :caption: 瀏覽器後端

    doc/backends/backends_doc.rst
    doc/browser_internals/browser_internals_doc.rst

.. _zh-quality:

第 7 章：測試函式庫
-------------------

品質、安全、資料與 API 的輔助工具，以及依主題整理的函式庫。

.. toctree::
    :maxdepth: 2
    :caption: 測試函式庫

    doc/quality_security/quality_security_doc.rst
    doc/data_auth_api/data_auth_api_doc.rst
    doc/tooling/tooling_doc.rst
    doc/specialized_modules/specialized_modules_doc.rst

.. _zh-integrations:

第 8 章：整合
-------------

錄製器、編輯器、通知、桌面控制、MCP 用戶端與本地代理。

.. toctree::
    :maxdepth: 2
    :caption: 整合

    doc/integrations/integrations_doc.rst
    doc/mcp_claude/mcp_claude_doc.rst
    doc/integrations/local_agent_doc.rst
    doc/integrations/issue_worker_doc.rst

.. _zh-reference:

第 9 章：範例與參考
-------------------

.. toctree::
    :maxdepth: 2
    :caption: 參考

    doc/cookbook/cookbook_doc.rst
    doc/api_reference/api_reference.rst
