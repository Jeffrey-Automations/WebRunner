Tools for writing and maintaining tests
=======================================

Function names are relative to ``je_web_runner.utils``. Many are also flags of the command line
(:doc:`../cli/cli_doc`).

Writing tests faster
--------------------

.. list-table::
   :header-rows: 1
   :widths: 48 52

   * - Function
     - Use
   * - ``recorder`` (``WR_recorder_start``, ``WR_recorder_save``)
     - Record what you do in the browser as a draft (:doc:`../integrations/integrations_doc`)
   * - ``pom_codegen.codegen.discover_elements_from_html(html)``, ``render_pom_module(elements)``
     - A Python class with one ``TestObject`` for each element that has a test id, id or name
   * - ``md_authoring.markdown_to_actions.parse_markdown(text)``
     - Turn a list written in plain words into actions
   * - ``form_autofill.autofill.plan_fill_actions(fields, fixture)``
     - Actions that fill a form, with each field recognised by its name, label or type
   * - ``storybook.discovery.discover_stories(source)``, ``plan_actions_for_stories``
     - Actions that visit every Storybook story
   * - ``action_formatter.formatter.format_file(path)``
     - The standard layout, as ``--format``

``parse_markdown`` understands these lines. Any other line becomes a ``WR_note``.

.. code-block:: text

    - open https://example.com
    - type "alice" into #user
    - click button[type=submit]
    - wait 1s
    - assert title "Dashboard"
    - press Enter
    - screenshot
    - run template accept_cookies
    - quit

Making tests reliable
---------------------

.. list-table::
   :header-rows: 1
   :widths: 48 52

   * - Function
     - Use
   * - ``WR_find_with_healing``, ``WR_register_fallback_locator``
     - Try other locators when the first one finds nothing
   * - ``smart_wait.smart_wait.wait_for_fetch_idle(driver)``, ``wait_for_spa_route_stable``
     - Wait until a single-page application has stopped loading
   * - ``adaptive_retry.policy.run_with_retry(func)``
     - Repeat only failures that look temporary
   * - ``browser_pool.pool.BrowserPool(factory, size)``
     - Reuse started browsers
   * - ``driver_pin.pinner.install_for_browser(pin_file, browser)``
     - Use a fixed driver version from a file

``WR_sleep`` waits a fixed time. A negative or non-numeric ``seconds`` raises ``ValueError``.

Running only what matters
-------------------------

.. code-block:: python

    from je_web_runner.utils.impact_analysis import affected_action_files, build_index

    index = build_index("./actions", cache_path=".webrunner_impact_cache.json")
    print(affected_action_files(index, locators=["primary_cta"]))

The index knows which files use which locators, URLs, templates and commands. ``--affected-by`` and
``--changed-since`` use it. ``coverage_map.coverage.build_coverage_map("./actions")`` lists the routes the files visit,
and ``uncovered(routes)`` on the result the ones they do not.

Moving to Playwright
--------------------

.. list-table::
   :header-rows: 1
   :widths: 48 52

   * - Function
     - Use
   * - ``sel_to_pw.translate_for_backend(actions, backend)``
     - The strict translation behind ``--backend``. It raises ``BackendTranslationError`` and lists every command with no
       faithful equivalent.
   * - ``sel_to_pw.how_translated(command, backend)``
     - What happens to one command
   * - ``sel_to_pw.translate_action_list(actions)``
     - A simpler rewrite to ``WR_pw_*`` for a file you will then edit
   * - ``sel_to_pw.translate_python_source(text)``
     - Suggestions for Selenium code in Python

Other helpers
-------------

``bidi_backend.bridge.BidiBridge().subscribe(target, event, callback)`` listens to console and network events on either
backend.
