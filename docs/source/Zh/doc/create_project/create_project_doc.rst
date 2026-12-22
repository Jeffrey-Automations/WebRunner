建立專案
========

起始工作區
----------

.. code-block:: bash

    webrunner --init my_tests

會寫出：

.. code-block:: text

    my_tests/
    ├── actions/sample.json              # 範例動作檔
    ├── .webrunner/action-schema.json    # 給編輯器用的 JSON schema
    ├── .webrunner/drivers.json          # 固定驅動程式版本的範本
    ├── .webrunner/ledger.json           # 空的執行紀錄
    ├── .githooks/pre-commit             # commit 前檢查動作檔
    ├── .github/workflows/webrunner.yml  # GitHub Actions 工作流程
    ├── .gitignore
    └── README.md

目錄必須位於工作目錄之內。已存在的檔案會保留。在 Python 中使用 ``init_workspace``：

.. code-block:: python

    from je_web_runner.utils.bootstrapper import init_workspace

    init_workspace("my_tests")

Python 腳本範本
---------------

``create_project_dir`` 是較舊的範本，會寫出範例動作檔與執行它們的 Python 腳本：

.. code-block:: python

    from je_web_runner import create_project_dir

    create_project_dir(project_path=".", parent_name="WebRunner")

.. code-block:: text

    WebRunner/
    ├── keyword/
    │   ├── keyword1.json          # 開啟 Firefox 並調整視窗大小
    │   ├── keyword2.json          # 開啟頁面並在欄位輸入
    │   └── bad_keyword_1.json     # 載入執行器會拒絕的套件
    └── executor/
        ├── executor_one_file.py   # 執行 keyword1.json
        ├── executor_folder.py     # 執行 keyword/ 內的所有檔案
        └── executor_bad_file.py   # 執行 bad_keyword_1.json，會失敗

.. list-table::
   :header-rows: 1
   :widths: 25 25 50

   * - 參數
     - 預設值
     - 說明
   * - ``project_path``
     - 工作目錄
     - 建立專案目錄的位置
   * - ``parent_name``
     - ``"WebRunner"``
     - 專案目錄的名稱

同名的既有檔案會被覆寫。
