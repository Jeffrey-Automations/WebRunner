Quality and security
====================

This page covers checks of a page and checks of the tests themselves. More audits are in
:doc:`../specialized_modules/specialized_modules_doc`. Function names are relative to ``je_web_runner.utils``.

Checking action files
---------------------

``webrunner --lint PATH`` (``WR_lint_action``) reports:

.. list-table::
   :header-rows: 1
   :widths: 34 66

   * - Rule
     - Problem
   * - ``unknown_command``
     - The command does not exist
   * - ``unknown_argument``, ``missing_argument``, ``too_many_arguments``
     - The arguments do not fit the command
   * - ``legacy_name``
     - The command has a newer name; ``webrunner --migrate PATH`` rewrites it
   * - ``block_shape``
     - A block is not a list of actions
   * - ``while_without_limit``
     - ``WR_while`` has no ``max_iterations``
   * - ``undefined_variable``
     - No action of the file sets the variable. This is information only, because a caller may set it.

It also reports hard-coded URLs, scripts that look dangerous, missing tags and repeated actions. Actions inside blocks,
``setup`` and ``teardown`` are checked too.

.. list-table::
   :header-rows: 1
   :widths: 46 54

   * - Function
     - Use
   * - ``secrets_scanner.scanner.scan_action_file(path)`` (``WR_scan_secrets_file``)
     - Find passwords and tokens written into an action file
   * - ``linter.locator_strength.score_locator(strategy, value)``
     - Rate a locator from 0 to 100

Running files you did not write
-------------------------------

.. code-block:: python

    from je_web_runner.utils.executor.action_executor import executor

    executor.set_allow_arbitrary_script(False)     # refuse JavaScript and raw CDP commands

Packages are refused by default (:doc:`../package_manager/package_manager_doc`). To refuse more commands, run the file in
``with executor.restricted({"WR_http_get"}):``.

Accessibility
-------------

.. code-block:: python

    from je_web_runner import load_axe_source, selenium_run_audit, summarise_violations

    result = selenium_run_audit(load_axe_source("axe.min.js"))
    print(summarise_violations(result))

WebRunner does not contain axe-core. Download ``axe.min.js`` yourself. The commands are ``WR_a11y_load_axe``,
``WR_a11y_run_audit``, ``WR_pw_a11y_run_audit`` and ``WR_a11y_summarise``.

To accept known violations and fail only on new ones, use ``accessibility.a11y_diff.diff_violations(baseline, current)``
and ``assert_no_regressions(diff)``.

Performance
-----------

``WR_assert_web_vitals`` checks LCP, CLS, INP and FCP of the current page, on either backend. The limits are Google's
"good" values unless you pass ``budgets``. A failure names the metric, its rating and what caused it.

.. code-block:: json

    [
      ["WR_to_url", {"url": "https://example.com"}],
      ["WR_assert_web_vitals", {"budgets": {"lcp": 2500, "cls": 0.1}}]
    ]

.. list-table::
   :header-rows: 1
   :widths: 46 54

   * - Function
     - Use
   * - ``lighthouse.lighthouse_runner.run_lighthouse(url)``, ``assert_scores(result, thresholds)``
     - Scores from the ``lighthouse`` program, which must be installed (``npm install -g lighthouse``). Only that program
       is started; options that load other code are refused
   * - ``perf_metrics.budgets.load_budgets(source)``, ``evaluate_metrics``, ``assert_within_budget``
     - Budgets for each route
   * - ``WR_throttle``, ``WR_pw_throttle``
     - Slow the network down: ``slow_3g``, ``offline`` and other presets. Chromium only.

Comparing screenshots and text
------------------------------

.. code-block:: json

    [
      ["WR_capture", {"name": "result", "action":
        ["WR_visual_compare", {"baseline_path": "baseline/home.png", "diff_path": "diff/home.png"}]}],
      ["WR_assert_var", {"var": "result.match", "op": "truthy"}]
    ]

Create the baseline once with ``WR_visual_capture_baseline``. ``WR_visual_compare`` does not fail by itself: it returns
whether the images match, the number of differing pixels and the path of the difference image, so check the result as
above. ``visual_review.review_server.VisualReviewServer(baseline_dir,
current_dir).start()`` opens a local page that shows both images and lets you accept the new one. It answers only
requests that name an IP address, ``localhost``, this machine or its own ``host``, and refuses others with status 403.
Pass ``host`` if you open it under another name.

.. image:: ../../../_static/intro/visual_review.png
   :alt: The review page: one picture that differs, with a button to accept it, and one that matches
   :width: 100%

``WR_match_snapshot`` and ``WR_update_snapshot`` do the same for text, and show a diff when it changed.

Security and privacy
--------------------

.. list-table::
   :header-rows: 1
   :widths: 46 54

   * - Function
     - Use
   * - ``security_headers.headers_audit.audit_url(url)`` (``WR_audit_security_headers_url``)
     - Missing or weak HTTP security headers
   * - ``header_tampering.tamper.HeaderTampering()``
     - Set or remove request headers on a Playwright page
   * - ``pii_scanner.scanner.scan_text(text)``, ``assert_no_pii``, ``redact_text``
     - Find e-mail addresses, phone numbers, card numbers, IDs and IP addresses, or remove them
   * - ``license_scanner.scanner.scan_text(text)``, ``assert_allowed_licenses``
     - Licences named in a JavaScript bundle
   * - ``cookie_consent.consent.ConsentDismisser().dismiss(driver)`` (``WR_dismiss_cookie_consent``)
     - Accept common cookie banners, so that they do not cover the page

Only probe sites you are allowed to test.
