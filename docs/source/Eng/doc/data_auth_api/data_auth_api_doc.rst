Data, authentication and APIs
=============================

Function names are relative to ``je_web_runner.utils``.

Environments and secrets
------------------------

Keep addresses and passwords out of action files. Put them in ``.env`` files and read them as ``${ENV.KEY}``:

.. code-block:: bash

    webrunner -d actions/ --env staging      # loads .env.staging

.. code-block:: json

    [
      ["WR_to_url", {"url": "${ENV.BASE_URL}/login"}],
      ["WR_find_element_by", {"selector": "#password"}],
      ["WR_element_input", {"input_value": "${ENV.TEST_PASSWORD}"}]
    ]

``WR_load_env`` does the same inside a file. Do not commit ``.env`` files.

.. warning::

   The test record stores the arguments of browser calls after the placeholders were replaced. A password typed with
   ``WR_element_input`` is therefore readable in the reports. Use accounts made for testing, and keep reports private.

Datasets
--------

``--dataset FILE`` or ``meta.dataset`` runs a file once for each row of a CSV or JSON file. ``${ROW.column}`` reads the
current row. See :doc:`../action_executor/action_executor_doc`. From Python, use ``load_dataset_csv``,
``load_dataset_json`` and ``run_with_dataset``.

Generated data
--------------

.. list-table::
   :header-rows: 1
   :widths: 46 54

   * - Function
     - Use
   * - ``test_data.faker_integration.fake_email()``, ``fake_value(method)`` (``WR_faker_*``)
     - Random names, addresses and so on. Needs ``faker``; ``WR_faker_seed`` makes them repeatable.
   * - ``factories.factory.Factory(defaults).build()`` (``WR_user_factory`` and others)
     - Test objects with defaults
   * - ``snapshot.fixture_record.FixtureRecorder(path)``
     - Store a value on the first run and reuse it afterwards
   * - ``database.fixtures.load_fixture_file(path)``, ``load_into_connection``
     - Fill database tables from a JSON file
   * - ``testcontainers_integration.containers.start_postgres()``, ``start_redis()`` (``WR_tc_*``)
     - Throwaway services in Docker. Needs ``testcontainers``.

HTTP requests
-------------

.. code-block:: json

    [
      ["WR_http_post", {"url": "${ENV.API}/orders", "json": {"item": "book"}}],
      ["WR_http_assert_status", {"expected": 201}],
      ["WR_http_assert_json_contains", {"key": "status", "expected": "created"}]
    ]

There are ``WR_http_get``, ``WR_http_post``, ``WR_http_put``, ``WR_http_patch`` and ``WR_http_delete``. The assertions
check the last response. The same functions, without ``WR_``, can be imported from ``je_web_runner``.

Other keyword arguments go to ``requests``, for example ``verify`` with the path of your own CA bundle. ``verify`` cannot
turn certificate checks off: ``false`` is refused.

OAuth2 tokens
-------------

``auth.oauth`` has ``client_credentials_token``, ``password_grant_token`` and ``refresh_token_grant``
(``WR_oauth_client_credentials``, ``WR_oauth_password_grant``, ``WR_oauth_refresh_token``). With ``cache_key``, a token
is reused until 30 seconds before it expires.

Databases
---------

.. code-block:: json

    [["WR_db_assert_count", {
      "connection_url": "${ENV.DB_URL}",
      "sql": "select * from orders where email = :email",
      "params": {"email": "alice@example.com"},
      "expected": 1
    }]]

Also ``WR_db_query``, ``WR_db_assert_value``, ``WR_db_assert_exists`` and ``WR_db_assert_empty``. They need
``sqlalchemy``. Pass values in ``params``, never as part of the SQL text.

Mocks and contracts
-------------------

.. list-table::
   :header-rows: 1
   :widths: 46 54

   * - Function or class
     - Use
   * - ``api_mock.router.MockRouter()``
     - Answer a Playwright page's requests yourself, by exact URL, pattern or regular expression
   * - ``WR_route_mock``, ``WR_pw_route_mock``
     - The same as commands
   * - ``mock_services.servers.MockOAuthServer``, ``MockSmtpServer``, ``MockS3Storage``
     - Local stand-ins for these services
   * - ``har_replay.server.HarReplayServer(load_har(path))``
     - A local server that repeats the responses of a HAR file
   * - ``contract_testing.contract.validate_response(body, schema)``, ``validate_against_openapi``
     - Compare a response with a JSON schema or an OpenAPI document
   * - ``graphql.client.GraphQLClient(endpoint).execute(query)``
     - GraphQL requests; ``extract_field(payload, "users[0].name")`` reads one value
