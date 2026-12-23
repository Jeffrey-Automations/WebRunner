資料、驗證與 API
================

函式名稱都相對於 ``je_web_runner.utils``。

環境與機密
----------

網址與密碼不要寫在動作檔中。請放在 ``.env`` 檔，以 ``${ENV.KEY}`` 讀取：

.. code-block:: bash

    webrunner -d actions/ --env staging      # 載入 .env.staging

.. code-block:: json

    [
      ["WR_to_url", {"url": "${ENV.BASE_URL}/login"}],
      ["WR_find_element_by", {"selector": "#password"}],
      ["WR_element_input", {"input_value": "${ENV.TEST_PASSWORD}"}]
    ]

``WR_load_env`` 可在檔案中做同樣的事。請勿 commit ``.env`` 檔。

.. warning::

   測試紀錄保存的是瀏覽器呼叫在佔位符替換後的引數，所以用 ``WR_element_input`` 輸入的密碼會出現在報告中。請使用測試專用的帳號，並且不要公開報告。

資料集
------

``--dataset FILE`` 或 ``meta.dataset`` 會對 CSV 或 JSON 檔的每一列執行一次檔案，以 ``${ROW.column}`` 讀取目前的列。請見
:doc:`../action_executor/action_executor_doc`。在 Python 中，使用 ``load_dataset_csv``、``load_dataset_json`` 與 ``run_with_dataset``。

產生資料
--------

.. list-table::
   :header-rows: 1
   :widths: 46 54

   * - 函式
     - 用途
   * - ``test_data.faker_integration.fake_email()``、``fake_value(method)`` （``WR_faker_*``）
     - 隨機的姓名、地址等資料。需要 ``faker``；``WR_faker_seed`` 讓結果可以重現。
   * - ``factories.factory.Factory(defaults).build()`` （``WR_user_factory`` 等）
     - 帶有預設值的測試物件
   * - ``snapshot.fixture_record.FixtureRecorder(path)``
     - 第一次執行時保存值，之後重複使用
   * - ``database.fixtures.load_fixture_file(path)``、``load_into_connection``
     - 從 JSON 檔填入資料表
   * - ``testcontainers_integration.containers.start_postgres()``、``start_redis()`` （``WR_tc_*``）
     - Docker 中用完即丟的服務。需要 ``testcontainers``。

HTTP 請求
---------

.. code-block:: json

    [
      ["WR_http_post", {"url": "${ENV.API}/orders", "json": {"item": "book"}}],
      ["WR_http_assert_status", {"expected": 201}],
      ["WR_http_assert_json_contains", {"key": "status", "expected": "created"}]
    ]

可用的指令有 ``WR_http_get``、``WR_http_post``、``WR_http_put``、``WR_http_patch`` 與 ``WR_http_delete``。斷言檢查最後一次回應。去掉 ``WR_`` 的同名函式可從
``je_web_runner`` 匯入。

其他具名引數會交給 ``requests``，例如以 ``verify`` 指定自己的 CA 憑證檔路徑。``verify`` 不能用來關閉憑證檢查，``false`` 會被拒絕。

OAuth2 權杖
-----------

``auth.oauth`` 提供 ``client_credentials_token``、``password_grant_token`` 與 ``refresh_token_grant``
（``WR_oauth_client_credentials``、``WR_oauth_password_grant``、``WR_oauth_refresh_token``）。設定 ``cache_key`` 時，權杖會重複使用到過期前 30 秒。

資料庫
------

.. code-block:: json

    [["WR_db_assert_count", {
      "connection_url": "${ENV.DB_URL}",
      "sql": "select * from orders where email = :email",
      "params": {"email": "alice@example.com"},
      "expected": 1
    }]]

另有 ``WR_db_query``、``WR_db_assert_value``、``WR_db_assert_exists`` 與 ``WR_db_assert_empty``。它們需要 ``sqlalchemy``。值請放在 ``params``，不要組進 SQL 文字。

模擬與合約
----------

.. list-table::
   :header-rows: 1
   :widths: 46 54

   * - 函式或類別
     - 用途
   * - ``api_mock.router.MockRouter()``
     - 自行回應 Playwright 頁面的請求，以完整網址、樣式或正規表示式比對
   * - ``WR_route_mock``、``WR_pw_route_mock``
     - 以指令做同樣的事
   * - ``mock_services.servers.MockOAuthServer``、``MockSmtpServer``、``MockS3Storage``
     - 這些服務在本機的替身
   * - ``har_replay.server.HarReplayServer(load_har(path))``
     - 重播 HAR 檔回應的本機伺服器
   * - ``contract_testing.contract.validate_response(body, schema)``、``validate_against_openapi``
     - 將回應與 JSON schema 或 OpenAPI 文件比較
   * - ``graphql.client.GraphQLClient(endpoint).execute(query)``
     - GraphQL 請求；``extract_field(payload, "users[0].name")`` 讀取其中一個值
