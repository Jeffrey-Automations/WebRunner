Diagnosing failures
===================

Evidence for each failure
-------------------------

.. code-block:: toml

    # webrunner.toml
    failure_screenshot_dir = "artifacts/failures"
    failure_bundle_dir = "artifacts/bundles"

* **Screenshot**: one PNG for each failed action, named after the time and the command. While a Playwright trace is
  recording (``WR_pw_tracing_start``), the trace so far is saved beside it.
* **Failure bundle**: one zip for each failed action, with the action, the error, a screenshot and the page's HTML.

From Python, use ``executor.set_failure_screenshot_dir(path)`` and ``executor.set_failure_bundle_dir(path)``.

These turn a run into something you can look through:

.. list-table::
   :header-rows: 1
   :widths: 46 54

   * - Function in ``je_web_runner.utils``
     - Use
   * - ``replay_studio.replay_studio.export_replay_studio(output_path, screenshot_dir=...)``
     - A timeline of the steps with their screenshots, as one HTML file
   * - ``failure_bundle.bundle.FailureBundle(test_name, error_repr)``
     - Build a bundle yourself: add a screenshot, DOM, console, network or any file, then ``write(path)``
   * - ``failure_cluster.clustering.cluster_failures(failures)``
     - Group failures with the same cause. Times, paths and numbers in the messages are ignored.
   * - ``har_diff.har_diff.diff_har_files(left, right)``
     - Requests that were added, removed or changed status between two HAR files
   * - ``observability.timeline.build(spans, console, responses)``
     - Merge spans, console messages and responses by time

Console and network
-------------------

.. code-block:: json

    [
      ["WR_new_driver", {"webdriver_name": "chrome", "enable_bidi": true}],
      ["WR_event_capture_start"],
      ["WR_to_url", {"url": "https://example.com"}],
      ["WR_assert_no_console_errors"],
      ["WR_assert_no_5xx"]
    ]

On Playwright, use the same names with ``WR_pw_``.

Dashboards
----------

**Live progress** shows the records of the current process while it runs:

.. code-block:: python

    from je_web_runner.utils.dashboard.live_dashboard import start_dashboard

    start_dashboard("127.0.0.1", 8080)

**History** shows runs, daily pass rate, flaky tests, quarantine, locators, schedule and triage. It reads the files other
modules write:

.. code-block:: python

    from je_web_runner import DashboardConfig, DashboardServer

    server = DashboardServer(DashboardConfig(ledger_path="ledger.json", quarantine_path="quarantine.json"))
    server.start()
    print(server.url)

.. image:: ../../../_static/intro/dashboard.png
   :alt: The overview: runs, pass rate, failed and flaky tests, and the pass rate by day
   :width: 100%

.. list-table::
   :header-rows: 1
   :widths: 34 66

   * - ``DashboardConfig`` field
     - Source
   * - ``ledger_path``
     - The ledger of ``--ledger``
   * - ``quarantine_path``
     - The quarantine registry of ``flake_detector``
   * - ``locator_findings_path``
     - A report of ``locator_health``
   * - ``schedule_path``
     - A schedule of ``test_scheduler``
   * - ``triage_report_path``
     - A report of ``failure_triage``

A field you leave out gives an empty page that says which field to set. The same data is available as JSON below
``/api/``, for example ``/api/runs``.

Both dashboards listen on ``127.0.0.1`` and have no login. Do not expose them to a network you do not trust. They answer
requests for an IP address, ``localhost``, the name of the computer and the host they were started with; a request for any
other name gets status 403.

OpenTelemetry
-------------

.. code-block:: python

    from je_web_runner.utils.observability.otel_tracing import install_executor_tracing

    install_executor_tracing("my-tests")

Every action becomes a span. Install ``opentelemetry-sdk`` first. By default spans go to the console. To send them to a
collector, use ``configure_otlp_export`` in ``je_web_runner.utils.observability.otlp_exporter``.

Monitoring and long runs
------------------------

.. list-table::
   :header-rows: 1
   :widths: 46 54

   * - Function or class in ``je_web_runner.utils``
     - Use
   * - ``synthetic_monitoring.monitor.SyntheticMonitor(alert_sink)``
     - Run checks repeatedly and alert when a check starts to fail or recovers
   * - ``memory_leak.detector.detect_growth(driver, action)``
     - Repeat an action and measure how the JavaScript heap grows
   * - ``trace_recorder.recorder.TraceRecorder``
     - Start and stop Playwright traces
   * - ``csp_reporter.reporter.CspViolationCollector``
     - Collect Content Security Policy violations on a page
