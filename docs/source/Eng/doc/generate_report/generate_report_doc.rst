Reports
=======

The quickest way to a report is the command line:

.. code-block:: bash

    webrunner -d actions/ --report reports/run

From Python or an action file, turn recording on first, run the actions, then write the reports:

.. code-block:: json

    [
      ["WR_set_record_enable", {"set_enable": true}],
      ["WR_new_driver", {"webdriver_name": "chrome"}],
      ["WR_to_url", {"url": "https://example.com"}],
      ["WR_quit_all"],
      ["WR_generate_all_reports", {"base_name": "reports/run"}]
    ]

Formats
-------

``base`` stands for the name you give.

.. list-table::
   :header-rows: 1
   :widths: 14 34 34 18

   * - Format
     - Files
     - Python function
     - Good for
   * - HTML
     - ``base.html``
     - ``generate_html_report(base)``
     - Reading
   * - Interactive
     - ``base.html``; from the command line ``base_interactive.html``
     - ``generate_interactive_html_report(base)``
     - Finding a cause
   * - JSON
     - ``base_success.json``, ``base_failure.json``
     - ``generate_json_report(base)``
     - Other programs
   * - XML
     - ``base_success.xml``, ``base_failure.xml``
     - ``generate_xml_report(base)``
     - Other programs
   * - JUnit
     - ``base_junit.xml``
     - ``generate_junit_xml_report(base)``
     - CI systems
   * - Allure
     - one result file in a directory
     - ``generate_allure_report(directory)``
     - Allure

The functions are imported from ``je_web_runner``, and each has a command with the prefix ``WR_``. ``generate_html()``,
``generate_json()``, ``generate_xml()``, ``generate_junit_xml()`` and ``generate_allure()`` return the content instead of
writing it.

A report function raises when there are no records, usually because recording was off.

.. note::

   The reports list calls to the browser, and each command of an action file that made none, such as ``WR_assert_var``
   or an HTTP assertion. See :doc:`../test_record/test_record_doc`.

All formats at once
-------------------

.. code-block:: python

    from je_web_runner.utils.generate_report.report_manifest import generate_all_reports

    generate_all_reports("reports/run", allure_dir="reports/allure")

This also writes ``reports/run.manifest.json``, which maps each format to the files that were written. Without
``allure_dir``, Allure is left out.

The interactive report
----------------------

It is a single HTML file that needs no network and no script:

.. code-block:: python

    from je_web_runner import generate_interactive_html_report

    generate_interactive_html_report(
        "run", screenshot_dir="failures", har_path="run.har", a11y_results="axe.json",
    )

* A timeline of every step, with failures opened, and the screenshots of ``screenshot_dir`` under the step they belong to
* The full error of each failure, with a comparison when two values differ
* A network waterfall from a HAR file
* Accessibility violations from axe-core, by impact

``screenshot_dir``, ``har_path`` and ``a11y_results`` are optional. A report written by ``--report-format interactive``
takes the screenshots from ``failure_screenshot_dir`` of the project configuration (:doc:`../cli/cli_doc`). Failure
screenshots of earlier runs in the same directory are left out.

.. image:: ../../../_static/intro/report.png
   :alt: A failed WR_assert_var step with the expected and actual value and a screenshot of the page
   :width: 100%

JUnit details
-------------

Each action file is one ``<testsuite>`` named after the file. The time of a step is the time since the step before it.
Steps that belong to no file, such as those of ``--execute_str``, form one suite named ``webrunner``.

Merging
-------

``webrunner --merge-reports OUT BASE...`` merges the JSON and JUnit reports of several runs. From Python, use
``merge_reports(output_base, bases)`` in ``je_web_runner.utils.generate_report.report_merge``.

Trends and pull request comments
--------------------------------

.. list-table::
   :header-rows: 1
   :widths: 46 54

   * - Function in ``je_web_runner.utils``
     - Use
   * - ``trend_dashboard.trend.compute_trend(ledger_path)``, ``render_html(trend)``
     - Pass rate and duration per day, from a ledger, as an HTML page
   * - ``pr_comment.poster.post_or_update_comment(repo, pr_number, body, token)``
     - One pull request comment that later runs update
   * - ``a11y_trend.trend.aggregate_history(history)``, ``render_html(points)``
     - Accessibility violations per day and impact
   * - ``perf_drift.drift.detect_drift(metrics)``, ``assert_no_regression(report)``
     - A slow decline of performance figures
   * - ``workspace_lock.lock.build_lock()``, ``write_lock``, ``diff_locks``
     - Record the package, driver and browser versions of a run, and compare two
