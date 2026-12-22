Recorder, editors, notifications and desktop control
====================================================

.. contents:: On this page
   :local:
   :depth: 1

Recorder
--------

The recorder watches what you do in the browser and writes a draft action file.

.. code-block:: python

    from je_web_runner import execute_one, get_webdriver_manager

    get_webdriver_manager("chrome").webdriver_wrapper.to_url("https://example.com")
    execute_one(["WR_recorder_start"])
    input("Use the page, then press Enter here")
    execute_one(["WR_recorder_save", {"output_path": "draft.json"}])

* It records clicks, typed values, selections, checkboxes, named keys such as Enter, and address changes.
* **Alt+click** an element to record a check of its text instead of a click.
* On Playwright, use ``WR_pw_recorder_start`` and ``WR_pw_recorder_save``. The draft then has ``WR_pw_*`` commands.
* The recording lives in the page. After a full page load, save or pull the events with ``WR_recorder_pull_events`` and
  start the recorder again.
* Passwords, card numbers, tokens and similar values are masked. Read the draft before you share it all the same.

Editors
-------

**JSON schema.** ``webrunner --export-schema action-schema.json`` writes a schema that knows every command and its
arguments. ``docs/ide/`` in the repository has settings for VS Code and JetBrains.

**Language server.** ``webrunner-lsp`` (``python -m je_web_runner.action_lsp``) works with any editor that speaks LSP:

* completion of command names, argument names and variables
* the description of a command when you point at it
* the findings of the linter while you type, with a quick fix for legacy names
* formatting

``docs/ide/action-lsp.md`` shows how to connect an editor.

Notifications and tickets
-------------------------

.. code-block:: python

    from je_web_runner import notify_run_summary

    notify_run_summary("https://hooks.example.com/services/your-webhook")

.. list-table::
   :header-rows: 1
   :widths: 46 54

   * - Function or command
     - Use
   * - ``notify_run_summary(webhook_url)`` (``WR_notify_run_summary``)
     - Send the number of passed and failed steps to Slack or another webhook
   * - ``notify_slack``, ``notify_webhook``
     - Send your own message
   * - ``slack_digest`` (``WR_slack_digest_payload``, ``WR_slack_digest_teams_card``)
     - A longer summary for Slack or Teams
   * - ``jira_create_failure_issues`` (``WR_jira_create_failure_issues``)
     - Create a Jira issue for each failure
   * - ``emit_from_junit_xml`` (``WR_gh_emit_from_junit_xml``)
     - GitHub Actions annotations (:doc:`../ci/ci_doc`)

A webhook address is a secret. Read it from the environment.

Desktop control with AutoControl
--------------------------------

Some things lie outside the page: a file dialog of the operating system, or a password dialog of the browser. AutoControl
(``je_auto_control``) reaches them with the real mouse and keyboard.

.. code-block:: bash

    pip install je_web_runner[autocontrol]

.. list-table::
   :header-rows: 1
   :widths: 36 64

   * - Command
     - Use
   * - ``WR_ac_available``
     - Whether AutoControl is installed
   * - ``WR_ac_list_commands``
     - The ``AC_*`` commands that may be used
   * - ``WR_ac_run``
     - Run one AutoControl action: ``["WR_ac_run", [["AC_write", {"write_string": "hello"}]]]``
   * - ``WR_ac_run_actions``
     - Run a list of them. The first failure stops it.
   * - ``WR_ac_fill_native_file_dialog``
     - Type ``file_path`` into the open or save dialog and press Enter
   * - ``WR_ac_assert_image_on_screen``
     - Fail unless the picture ``image_path`` is on the screen
   * - ``WR_ac_click_element_native``
     - Click an element with the real mouse
   * - ``WR_ac_basic_auth``
     - Answer the browser's user name and password dialog

The browser window must be visible on this machine and must not be covered. Headless and remote Selenium browsers are
refused. Playwright does not say whether it is headless, so start it with ``headless=False`` yourself.

**Clicking.** ``WR_ac_click_element_native`` takes ``selector`` and ``by``, or uses the current element. It assumes a page
zoom of 100 %. On a zoomed page, pass the display's scale, for example ``"scale": 1.25``.

**Basic authentication.** Pass the names of two environment variables, never the values:

.. code-block:: json

    [["WR_ac_basic_auth", {"username_env": "SITE_USER", "password_env": "SITE_PASSWORD", "url": "${ENV.SITE}"}]]

Give the page as ``url``. An ordinary ``WR_to_url`` would wait for the dialog until it times out. The address must be HTTPS,
or a local one, and must not contain credentials. The values are typed with ``AC_write_secret``, which keeps them out of
logs and records. On Playwright, use the ``http_credentials`` option with ``WR_pw_set_context_options`` instead.

**What is refused.** Commands that start programs, load packages, run action files or call back into WebRunner are refused,
at any depth. A failed AutoControl action raises ``AutoControlBridgeError``.

Language models
---------------

WebRunner contains no model and no client for one. You register a function that takes a prompt and returns text:

.. code-block:: python

    from je_web_runner.utils.ai_assist.llm_assist import set_llm_callable, suggest_locator

    set_llm_callable(my_model)
    print(suggest_locator("<button id='go'>Go</button>", "the Go button"))

.. list-table::
   :header-rows: 1
   :widths: 46 54

   * - Function
     - Use
   * - ``suggest_locator(html, description)``
     - A locator for a described element
   * - ``llm_self_heal_locator(name, html_provider)``
     - A new locator for a saved name that no longer works
   * - ``generate_actions_from_prompt(request)``
     - A draft action list from a description
   * - ``explain_failure(test_name, error_repr)``
     - A likely cause, evidence and next steps

What you pass, including page HTML, goes to the model you registered.

To let an AI client use WebRunner, see :doc:`../mcp_claude/mcp_claude_doc`. For a local browser agent, see
:doc:`local_agent_doc`.
