Installation
============

WebRunner needs Python **3.11 or later** and a browser.

.. code-block:: bash

    pip install je_web_runner        # stable
    pip install je_web_runner_dev    # follows the dev branch

A new ``je_web_runner_dev`` is published when a push to ``dev`` passes the tests and changes what the package
ships. Install one of the two, not both: they contain the same modules.

Check the installation:

.. code-block:: bash

    webrunner --list-commands

What is installed
-----------------

These packages come with WebRunner:

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Package
     - Used for
   * - ``selenium``
     - The default browser backend
   * - ``webdriver-manager``
     - Downloading the browser driver
   * - ``requests``
     - HTTP commands and notifications
   * - ``python-dotenv``
     - ``.env`` files
   * - ``defusedxml``
     - Reading XML safely
   * - ``Pillow``
     - Comparing screenshots
   * - ``je_action_core``
     - The core of the action executor

The commands ``webrunner`` (also ``web_runner``), ``webrunner-mcp``, ``webrunner-lsp`` and
``webrunner-issue-worker`` are installed too, as is a pytest plugin that does nothing until a project turns it on
(:doc:`../ci/ci_doc`).

Optional packages
-----------------

Install these only for the feature you use. A command that needs a missing package says so when it runs.

.. list-table::
   :header-rows: 1
   :widths: 45 55

   * - Install
     - For
   * - ``pip install playwright``, then ``python -m playwright install``
     - Playwright backend (``WR_pw_*``) and async runs (``WR_apw_*``)
   * - ``pip install je_web_runner[autocontrol]``
     - Real mouse, keyboard and screen (``WR_ac_*``)
   * - ``pip install Appium-Python-Client``
     - Mobile sessions (``WR_appium_*``)
   * - ``pip install sqlalchemy``
     - Database checks (``WR_db_*``)
   * - ``pip install faker``
     - Random test data (``WR_faker_*``)
   * - ``pip install testcontainers``
     - Throwaway Postgres and Redis (``WR_tc_*``)
   * - ``pip install locust``
     - Load tests (``WR_locust_*``)
   * - ``pip install opentelemetry-sdk``
     - A trace span per action
   * - ``pip install websocket-client``
     - The background CDP event listener
   * - ``pip install tzdata``
     - Named time zones on Windows (``WR_dst_boundary_test_*``)

Browsers and drivers
--------------------

.. list-table::
   :header-rows: 1
   :widths: 25 20 20 35

   * - Browser
     - Selenium name
     - Playwright name
     - Notes
   * - Google Chrome
     - ``chrome``
     - ``chromium``
     -
   * - Chromium
     - ``chromium``
     - ``chromium``
     -
   * - Mozilla Firefox
     - ``firefox``
     - ``firefox``
     -
   * - Microsoft Edge
     - ``edge``
     - ``chromium``
     -
   * - Apple Safari
     - ``safari``
     - ``webkit``
     - Safari itself runs on macOS only and brings its own driver. Playwright's WebKit is the engine, not Safari.
   * - Internet Explorer
     - ``ie``
     - not available
     - Legacy

By default the driver is downloaded with ``webdriver-manager``. Pass ``"install_driver": false`` to
``WR_new_driver`` to leave the driver to Selenium Manager instead, for example on a machine that cannot reach
the download host:

.. code-block:: json

    [["WR_new_driver", {"webdriver_name": "chrome", "install_driver": false}]]

WebRunner runs on Windows, macOS, Linux and Raspberry Pi.
