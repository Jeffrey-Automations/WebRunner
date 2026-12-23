Action files
============

An action file is a list of commands that the executor runs in order. This page describes the format, variables,
control flow, reuse, and what happens when something fails.

Every command, with its arguments, is in ``docs/reference/command_reference.md`` in the repository, and in
``webrunner --list-commands``.

.. contents:: On this page
   :local:
   :depth: 1

Actions
-------

An action is a list: the command name, then its arguments.

.. code-block:: python

    ["command"]                              # no arguments
    ["command", {"key": "value"}]            # keyword arguments
    ["command", [arg1, arg2]]                # positional arguments
    ["command", [arg1], {"key": "value"}]    # both

A file holds a list of actions, or an object with the actions under ``webdriver_wrapper`` and settings under
``meta`` (see `File Settings`_). Both are JSON.

.. code-block:: json

    [
      ["WR_new_driver", {"webdriver_name": "chrome"}],
      ["WR_to_url", {"url": "https://example.com"}],
      ["WR_find_element_by", {"selector": "a"}],
      ["WR_element_click"],
      ["WR_quit_all"]
    ]

Check a file without running it with ``webrunner --lint FILE``. It finds unknown commands, misspelt or missing
arguments, legacy names and more.

Running actions
---------------

From the command line, ``webrunner -e FILE`` runs one file and ``webrunner -d DIR`` a directory
(:doc:`../cli/cli_doc`). From Python:

.. code-block:: python

    from je_web_runner import execute_action, execute_files, execute_one

    results = execute_action([["WR_to_url", {"url": "https://example.com"}], ["WR_get_title"]])
    url = execute_one(["WR_get_current_url"])
    execute_files(["login.json", "checkout.json"])

* ``execute_action`` runs a list and returns a dict from ``"execute: <action>"`` to the action's result. A repeated
  action gets ``#2``, ``#3`` and so on after its key. A failed action is recorded with its error and the next
  one runs.
* ``execute_one`` runs one action and returns its value. It raises ``WebRunnerExecuteException`` when the action
  fails, with the original error as its cause. It prints nothing.
* ``execute_files`` runs several files and returns their results in a list.

Commands you will use most
--------------------------

.. list-table::
   :header-rows: 1
   :widths: 22 78

   * - Task
     - Commands
   * - Browser
     - ``WR_new_driver``, ``WR_change_index_of_webdriver``, ``WR_attach_to_existing_browser``, ``WR_quit_current``,
       ``WR_quit_all``
   * - Navigation
     - ``WR_to_url``, ``WR_back``, ``WR_forward``, ``WR_refresh``, ``WR_get_current_url``, ``WR_get_title``
   * - Find
     - ``WR_find_element_by`` (``selector``, ``by``), ``WR_find_elements_by``, ``WR_find_recorded_element``
   * - Wait
     - ``WR_wait_for_element`` (``state``: ``present``, ``visible``, ``clickable``, ``hidden``), ``WR_wait_for_url``,
       ``WR_wait_for_title``, ``WR_wait_for_ready_state``, ``WR_sleep``
   * - Act on the current element
     - ``WR_element_click``, ``WR_element_input``, ``WR_element_clear``, ``WR_element_check``,
       ``WR_element_uncheck``, ``WR_element_hover``, ``WR_element_select_by_value``,
       ``WR_element_select_by_visible_text``, ``WR_element_submit``
   * - Read the current element
     - ``WR_element_inner_text``, ``WR_element_get_attribute``, ``WR_element_is_displayed``
   * - Keyboard and mouse
     - ``WR_press_keys``; ``WR_left_click``, ``WR_drag_and_drop`` and the other queued mouse commands, then
       ``WR_perform``
   * - Check
     - ``WR_assert_title``, ``WR_element_assert``, ``WR_check_current_webdriver``, ``WR_assert_var``
   * - Windows, frames, dialogs
     - ``WR_new_window``, ``WR_switch_to_window_by_url``, ``WR_close_window``, ``WR_iframe_switch_chain``,
       ``WR_switch``, ``WR_alert_accept``, ``WR_alert_dismiss``
   * - Screenshots and PDF
     - ``WR_save_screenshot``, ``WR_save_full_page_screenshot``, ``WR_print_page``
   * - Cookies
     - ``WR_get_cookies``, ``WR_add_cookie``, ``WR_save_cookies``, ``WR_load_cookies``, ``WR_delete_all_cookies``
   * - Files
     - ``WR_upload_file``, ``WR_set_download_directory``, ``WR_wait_for_download``
   * - JavaScript
     - ``WR_execute_script``, ``WR_execute_async_script``
   * - HTTP
     - ``WR_http_get``, ``WR_http_post``, ``WR_http_assert_status``, ``WR_http_assert_json_contains``
   * - Reports
     - ``WR_set_record_enable``, ``WR_generate_all_reports``

The Playwright commands start with ``WR_pw_``. :doc:`../backends/backends_doc` lists them next to these.

``WR_sleep`` waits a fixed number of seconds. Prefer a wait command: it returns as soon as the page is ready and
fails with a clear message when it is not.

The executor also registers harmless Python built-ins such as ``print``, ``len`` and ``sorted``. ``eval``, ``exec``
and ``open`` are not available.

Older names such as ``WR_get_webdriver_manager``, ``WR_SaveTestObject`` and ``WR_quit`` still work.
``webrunner --migrate PATH`` rewrites them.

Variables
---------

An action can store a value and later actions can use it. The executor replaces
``${name}`` in the arguments of an action just before the command is called.

.. code-block:: python

    [
        ["WR_set_var", {"name": "base", "value": "${ENV.BASE_URL}"}],
        ["WR_to_url", {"url": "${base}/login"}],
        ["WR_capture", {"name": "title", "action": ["WR_get_title"]}],
        ["WR_assert_title", {"value": "${title}"}],
    ]

* ``WR_set_var`` (``name``, ``value``) stores a value. ``WR_capture`` (``name``,
  ``action``) runs one action and stores what it returned; when that action
  fails, ``WR_capture`` fails and the variable is left as it was.
  ``WR_get_var`` (``name``, ``default``), ``WR_unset_var``, ``WR_clear_vars``
  and ``WR_list_vars`` (names only) read and remove them.
* ``${name}`` reads a variable, ``${name.key.0}`` a key of a dict or an index
  of a list, ``${ENV.KEY}`` an environment variable. ``ENV`` and ``ROW`` cannot
  be variable names.
* An argument that is exactly one placeholder gets the value with its type;
  inside a longer string the value is inserted as text.
* A placeholder that names nothing known is left as it is, so ``${ROW.col}``
  of a dataset and a JavaScript template literal in a script argument still
  work. A known variable with a path that does not exist fails the action.
* The command name is never replaced, so a variable cannot choose a command the
  gates refuse. The record of an action shows it as written, not the expanded
  values; the values a Selenium wrapper call records are the expanded ones.
* ``WR_execute_action``, ``WR_run_with_dataset`` and ``WR_capture`` hold actions
  to run later: their placeholders are expanded when each nested action runs.
* Variables belong to the executor (``executor.variables``, a
  ``je_web_runner.utils.flow.VariableStore``) and stay until ``WR_clear_vars``.
  In a directory run, later files see the variables of earlier ones;
  ``--parallel-mode process`` gives each worker its own, and the async executor
  gives each list a copy (``Executor.isolated_variables``) that ends with the list.

Control Flow
------------

Blocks decide which actions run. Their actions are ordinary actions, so blocks
nest.

.. code-block:: python

    [
        ["WR_for_each", {"items": ["/", "/pricing", "/docs"], "var": "path", "do": [
            ["WR_to_url", {"url": "${base}${path}"}],
            ["WR_if", {
                "condition": {"succeeds": ["WR_wait_for_element", {"selector": "#cookie-banner", "timeout": 2}]},
                "then": [["WR_dismiss_cookie_consent"]],
            }],
        ]}],
        ["WR_try", {
            "do": [["WR_retry_block", {"retries": 2, "backoff": 1, "do": [
                ["WR_refresh"],
                ["WR_wait_for_title", {"pattern": "Dashboard", "timeout": 5}],
            ]}]],
            "on_error": [["WR_save_screenshot", {"file_path": "dashboard_never_loaded.png"}], ["WR_fail", {"message": "${error}"}]],
            "always": [["WR_quit_all"]],
        }],
    ]

* ``WR_if`` (``condition``, ``then``, ``otherwise``) runs ``then`` when the
  condition holds and ``otherwise`` when it does not.
* ``WR_for_each`` (``items``, ``do``, ``var``, ``index_var``) runs ``do`` once per
  element of a list (or of a ``${name}`` that holds one). The element is the
  variable ``var`` (``item`` by default) and its position from 0 is
  ``index_var``; both end with the loop.
* ``WR_repeat`` (``times``, ``do``, ``index_var``) runs ``do`` a fixed number of
  times.
* ``WR_while`` (``condition``, ``do``, ``max_iterations``) runs ``do`` while the
  condition holds. ``max_iterations`` is required; the loop fails when the
  condition still holds after that many rounds.
* ``WR_try`` (``do``, ``on_error``, ``always``): with ``on_error``, a failure in
  ``do`` runs it with the failure text as ``${error}`` and the action passes;
  without it the failure stays a failure. ``always`` runs in every case.
* ``WR_retry_block`` (``do``, ``retries``, ``backoff``) starts the whole block
  again when one of its actions fails, up to ``retries`` more times.
* ``WR_fail`` (``message``) fails. ``WR_assert_var`` (``var``, ``op``, ``value``)
  fails unless the variable satisfies the operator.

A condition is a JSON object, never code:

* ``{"var": "name.path", "op": "eq", "value": 1}`` compares a variable;
  placeholders in ``value`` are expanded. Operators: ``eq``, ``ne``, ``gt``,
  ``ge``, ``lt``, ``le``, ``contains``, ``in``, ``startswith``, ``endswith``,
  ``exists``, ``truthy`` (the default), ``falsy``. A variable that is not set is
  false for ``exists`` and ``truthy``, true for ``falsy`` and an error for the
  comparisons.
* ``{"succeeds": [action]}`` runs one action and is true when it does not fail.
* ``{"all": [...]}``, ``{"any": [...]}`` and ``{"not": ...}`` combine
  conditions; ``all`` and ``any`` stop at the first condition that decides.
* A plain value (``true``, ``"${flag}"``) is itself, after expansion.

The first action that fails stops its block and fails the action that holds the
block, which is recorded once. A failure the list handles on purpose (the action
of a ``succeeds`` condition, a ``WR_try`` with ``on_error``, an attempt that
``WR_retry_block`` or the retry policy repeats) is not a failure of the run: in
the test record its error text moves to ``handled_exception`` and
``program_exception`` is ``"None"``, so reports and ``--rerun-failed`` do not
count it. Every nested action passes the same gates as a
top-level one (refused commands, the arbitrary-script gate, the MCP policy) and
the retry policy, and its placeholders are expanded when it runs, so a loop sees
the values of each round.

Calling Another Action File
---------------------------

``WR_call_file`` (``path``, ``params``) runs the actions of another action file
in place, so a shared flow is written once.

.. code-block:: python

    # flows/login.json
    [
        ["WR_to_url", {"url": "${base}/login"}],
        ["WR_find_element_by", {"selector": "#user"}],
        ["WR_element_input", {"input_value": "${user}"}],
    ]

    # flows/checkout.json
    [
        ["WR_call_file", {"path": "login.json", "params": {"base": "${ENV.BASE_URL}", "user": "alice"}}],
        ["WR_to_url", {"url": "${ENV.BASE_URL}/cart"}],
    ]

* ``params`` become variables of the called file and end with the call. The
  caller's other variables are visible too.
* A relative ``path`` starts at the directory of the file making the call.
  ``execute_files``, ``Executor.execute_file`` and the CLI (``-e``, ``-d``) set
  that file; for ``--execute_str``, ``execute_action``, the socket server, the
  MCP tools there is none and the working directory is used.
  ``--parallel-mode async`` passes each list's file to the async executor.
* The called file must be below the working directory or below the directory
  of the file the run started from; ``..`` cannot reach anything else. A file
  that is already running cannot be called again, and calls nest at most 20
  deep.
* The first action that fails stops the called file and fails the
  ``WR_call_file`` action. ``WR_execute_files`` is the older command: it takes
  no parameters, resolves paths from the working directory, and records a
  failure without failing its own action.

Shared Locators
---------------

A locator file names the elements of a project in one place, so a change to the page is one edit:

.. code-block:: json

    {
      "login_button": {"by": "css selector", "value": "#login"},
      "user_field": {"by": "id", "value": "user"}
    }

.. code-block:: json

    [
      ["WR_load_locators", {"path": "locators.json"}],
      ["WR_find_recorded_element", {"element_name": "user_field"}],
      ["WR_element_input", {"input_value": "alice"}],
      ["WR_find_recorded_element", {"element_name": "login_button"}],
      ["WR_element_click"]
    ]

* ``by`` is a Selenium strategy: ``css selector`` (the default), ``id``, ``name``, ``xpath``, ``class name``,
  ``tag name``, ``link text`` or ``partial link text``.
* ``path`` is relative to the action file. ``--locators FILE`` or ``locators = ["locators.json"]`` in the project
  configuration loads a file for the whole run.
* ``WR_save_locator`` (``name``, ``value``, ``by``) stores one locator.
* The recorded-name commands of both backends take the name: ``WR_find_recorded_element``,
  ``WR_pw_find_element_with_test_object_record``.

File Settings
-------------

An object document carries its actions under ``webdriver_wrapper`` and settings
for its run under ``meta``. ``tags`` and ``depends_on`` are read by the CLI's
file selection; the executor reads the rest.

.. code-block:: json

    {
      "meta": {
        "tags": ["checkout"],
        "vars": {"base": "${ENV.BASE_URL}", "user": "alice"},
        "setup": [["WR_new_driver", {"webdriver_name": "chrome"}]],
        "teardown": [["WR_quit_all"]],
        "retries": 1,
        "fail_fast": true
      },
      "webdriver_wrapper": [
        ["WR_call_file", {"path": "login.json", "params": {"user": "${user}"}}],
        ["WR_to_url", {"url": "${base}/cart"}]
      ]
    }

* ``setup``: actions run before the file's own.
* ``teardown``: actions run after them, also when an earlier action failed and
  under fail-fast.
* ``vars``: default variables. Each is set unless a variable of that name
  already exists; placeholders in the value are expanded. In a file run by
  ``WR_call_file`` they fill the names ``params`` left out and end with the
  call.
* ``skip``: a reason, as text. The file's actions, ``setup`` and ``teardown``
  do not run; one ``WR_note`` action carrying ``skipped: <reason>`` is recorded
  instead. ``true`` without a reason is an error.
* ``retries`` (0 to 100) and ``retry_backoff`` (seconds): the retry policy for
  the actions of this file. The previous policy is restored afterwards.
* ``fail_fast``: ``true`` or ``false`` for this file, whatever the executor's
  setting.
* ``dataset``: a ``.csv`` or ``.json`` file (a relative path starts at the
  action file, and must stay below the working directory or the directory of
  the file the run started from), or the rows themselves as a list of objects.
  The file's own actions run once per row. Before each row the run inserts one
  ``WR_use_row`` action, which makes the row readable as ``${ROW.column}`` and
  its position from 0 as ``${ROW_INDEX}``; ``setup`` and ``teardown`` run once,
  around all rows. A column the row does not have is an error. CSV values are
  text; JSON values keep their type. The CLI's ``--dataset FILE`` gives the
  same to every file that has no ``meta.dataset`` of its own; a file run by
  ``WR_call_file`` uses only its own.

A ``meta`` key of the wrong shape raises ``FlowError`` before any action runs.

Fail-fast
---------

By default a failed action is recorded and the next one runs.
``executor.set_fail_fast(True)``, the action ``["WR_set_fail_fast"]`` (from the
next list on) or ``meta.fail_fast`` changes that: after the first failed action
of a list, the remaining ones are recorded as
``skipped: an earlier action of this list failed (fail-fast)`` and not run,
except the ``teardown`` actions. Skipped actions count as failed in the CLI's
exit status.

It applies to the actions of a list or file. A single ``execute_one`` call is
never skipped, a list run from inside an action (``WR_execute_action``) belongs
to that action, and a ``WR_try`` block that handles its failure does not trip
it. The async executor applies it per list.

State that belongs to one run (the variables of an isolated list, the files that are
running, the fail-fast run, a file's ``meta.retries``, the records being tracked) is
kept per context with ``contextvars``: every thread of ``--parallel`` and every list of
``--parallel-mode async`` has its own, and a worker thread the async executor starts for
a sync command sees the state of the list that started it.

Retries and Failure Evidence
----------------------------

.. code-block:: python

    from je_web_runner.utils.executor.action_executor import executor

    executor.set_retry_policy(retries=2, backoff=0.5)
    executor.set_failure_screenshot_dir("failures")
    executor.set_failure_bundle_dir("bundles")

* A retry policy repeats a failed action up to ``retries`` times. The pause grows with each attempt: ``backoff``
  seconds, then twice that, and so on.
* A screenshot directory receives one PNG for each failed action, and a Playwright trace while one is recording.
* A bundle directory receives one zip for each failed action, with the action, the error, a screenshot and the page's
  HTML.

``retries``, ``retry_backoff``, ``failure_screenshot_dir`` and ``failure_bundle_dir`` in the project configuration do
the same for a command-line run.

A failed Selenium call such as ``WR_to_url`` or ``WR_element_assert`` fails its action.
``executor.set_raise_wrapper_errors(False)``, or ``["WR_set_raise_wrapper_errors", [false]]`` first in a file, restores
the old behaviour of recording the error and letting the action pass.

Gates for Untrusted Files
-------------------------

.. code-block:: python

    executor.set_allow_arbitrary_script(False)
    executor.allow_packages("my_helpers")

* With the script gate closed, commands that run JavaScript or raw CDP are refused: ``WR_execute_script``,
  ``WR_execute_async_script``, ``WR_pw_evaluate``, ``WR_cdp``, ``WR_pw_cdp`` and the init-script commands. It is
  open by default.
* ``WR_add_package_to_executor`` refuses every package that ``allow_packages`` does not list. This is the default,
  because a file that can load ``os`` can run anything. An action file cannot change it.

See :doc:`../package_manager/package_manager_doc`.

Your Own Commands
-----------------

.. code-block:: python

    from je_web_runner import add_command_to_executor, execute_action

    def greet(name: str) -> str:
        return f"hello {name}"

    add_command_to_executor({"greet": greet})
    execute_action([["greet", {"name": "alice"}]])

Only functions and methods are accepted; anything else raises ``WebRunnerAddCommandException``. To share commands
between projects, publish them as a command plugin (:doc:`../package_manager/package_manager_doc`).

Library Commands
----------------

Every helper library under ``je_web_runner/utils`` can be used from an action
file. A library written for Python callers has adapter commands named
``WR_<library>_<verb>``; they take and return JSON values, so their results work
with ``WR_capture``, ``WR_if`` and ``WR_assert_var``.

.. code-block:: python

    [
        ["WR_to_url", {"url": "${base}/checkout"}],
        ["WR_sri_verify_assert_all_ok"],                                   # reads the current page
        ["WR_capture", {"name": "leaks", "action": ["WR_token_leak_detector_scan_page"]}],
        ["WR_assert_var", {"var": "leaks", "op": "eq", "value": []}],
        ["WR_wcag22_touch_target_audit_page"],
        ["WR_download_verify_assert", {"path": "downloads/invoice.pdf", "checks": {"min_size_bytes": 1024}}],
    ]

* The adapters live in ``je_web_runner/utils/executor/_commands_<theme>.py`` and
  are merged by ``_adapter_commands.py``. Each imports its library only when it is
  called, so importing ``je_web_runner`` does not load them.
* A library's commands usually come in three kinds: one that returns findings
  from data passed as arguments, one that reads the page of the current Selenium
  browser (``_page`` in its name, or a fallback when the data argument is
  omitted), and one with ``assert`` in its name that raises the library's own
  exception when the check fails. Page commands run only fixed scripts.
* ``_adapter_commands.PYTHON_ONLY`` names the subpackages without a command and
  the reason: they need caller-supplied Python callables or live objects, or they
  are part of the engine. ``test/unit_test/test_adapter_commands.py`` fails when a
  subpackage has neither a command nor a reason.
* ``_adapter_commands.NETWORK_COMMANDS`` (commands that contact a host an argument
  names) and ``PROCESS_COMMANDS`` (commands that start a local process) are refused
  by the MCP run tools unless ``WEBRUNNER_MCP_ALLOW_UNSAFE_COMMANDS=1``.
