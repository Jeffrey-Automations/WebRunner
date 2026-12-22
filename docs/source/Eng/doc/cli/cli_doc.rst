Command line
============

.. code-block:: bash

    webrunner -e actions.json            # run one file
    webrunner -d actions/                # run every .json file in a directory
    webrunner --execute_str '[["WR_note", {"text": "hello"}]]'

``webrunner``, ``web_runner`` and ``python -m je_web_runner`` are the same command.

The exit status is 0 when everything passed and 1 otherwise. A failed action does not stop its file, and a failed file
does not stop the run, unless ``--fail-fast`` is given. The last line on stderr says how many failed.

.. contents:: On this page
   :local:
   :depth: 1

Choosing files
--------------

These work with ``-d``.

.. list-table::
   :header-rows: 1
   :widths: 34 66

   * - Flag
     - Meaning
   * - ``--tag A,B``
     - Only files whose ``meta.tags`` has one of the tags
   * - ``--exclude-tag A,B``
     - Leave out files with any of the tags
   * - ``--shard INDEX/TOTAL``
     - One part of the files, for example ``1/4``. The split depends only on the paths, so it is the same on every
       machine.
   * - ``--affected-by KIND:VALUE``
     - Only files that use this ``locator``, ``url``, ``template`` or ``command``, for example
       ``locator:login_button``. Repeatable. ``@file`` reads one per line.
   * - ``--changed-since REF``
     - The action files changed in git since ``REF``, and the files that share a locator or template with them
   * - ``--impact-cache PATH``
     - Cache for the two flags above, so that only changed files are parsed
   * - ``--ledger FILE``
     - Append pass or fail for each file to a JSON ledger
   * - ``--rerun-failed FILE``
     - Only the files that ledger lists as failed
   * - ``--watch DIR``
     - Run again whenever a JSON file in ``DIR`` changes

Files with ``meta.depends_on`` run after the files they name. A file whose dependency failed is skipped and counts as
failed.

Running files in parallel
-------------------------

``--parallel N`` runs up to N files at a time. ``--parallel-mode`` says how:

.. list-table::
   :header-rows: 1
   :widths: 16 84

   * - Mode
     - Behaviour
   * - ``thread``
     - The default. All files share one set of browser wrappers, so use it only for files that open no browser, such as
       HTTP checks.
   * - ``process``
     - Each file runs in its own process with its own browser. Use this for browser tests.
   * - ``async``
     - All files share one headless Chromium, each in its own browser context, through the ``WR_apw_*`` commands. Needs
       Playwright. See :doc:`../orchestration/orchestration_doc`.

Variables and data
------------------

.. list-table::
   :header-rows: 1
   :widths: 34 66

   * - Flag
     - Meaning
   * - ``--var NAME=VALUE``
     - Set a variable, read as ``${NAME}``. ``VALUE`` is JSON when it parses as JSON, else text. Repeatable.
   * - ``--env NAME``
     - Load ``.env.NAME``, for ``${ENV.KEY}``
   * - ``--env-dir DIR``
     - Where the ``.env`` files are. Default: the working directory.
   * - ``--dataset FILE``
     - Run every file once per row of a ``.csv`` or ``.json`` file, read as ``${ROW.column}``. A file with its own
       ``meta.dataset`` keeps it.
   * - ``--locators FILE``
     - Load a locator file before the run. Repeatable.

How a run behaves
-----------------

.. list-table::
   :header-rows: 1
   :widths: 34 66

   * - Flag
     - Meaning
   * - ``--backend selenium|playwright``
     - Translate every action file to this backend before it runs. A file with a command that has no faithful equivalent
       is refused as a whole, and the message names each such command (:doc:`../backends/backends_doc`).
   * - ``--fail-fast``
     - Skip the rest of a file after its first failed action (``teardown`` still runs), and start no file after the
       first failed one. In parallel, files already running finish. ``--parallel-mode async`` still runs every file.
   * - ``--isolate-files``
     - Give every file its own variables and saved locators. The browser is not part of this: one that a file leaves open
       is open for the next. Works in sequential runs and with ``--parallel-mode process``.
   * - ``--failure-bundle DIR``
     - Write one zip for each failed action: the action, the error, a screenshot and the page's HTML
   * - ``--plugin NAME``
     - Load an installed command plugin (:doc:`../package_manager/package_manager_doc`). Repeatable.
   * - ``--step``
     - Pause before every action and at every ``WR_breakpoint``

By default the files of a run share variables and saved locators, so a file can pass only because an earlier one left
something behind. ``--isolate-files`` finds such files.

A failure bundle holds what the page showed. Treat it like a log: it may contain personal data. The action is stored as
written, with its placeholders.

While stepping, type ``n`` or Enter to run the action, ``c`` to continue to the next ``WR_breakpoint``, ``v`` to see the
variables, and ``q`` to stop. The actions inside a block run with their block. Without ``--step``, ``WR_breakpoint`` does
nothing, so one left in a file cannot hang a CI run.

Reports
-------

.. code-block:: bash

    webrunner -d actions/ --report reports/run

.. list-table::
   :header-rows: 1
   :widths: 34 66

   * - Flag
     - Meaning
   * - ``--report BASE``
     - Write the reports under this name after the run. This also turns recording on.
   * - ``--report-format LIST``
     - Any of ``json``, ``html``, ``xml``, ``junit``, ``allure`` and ``interactive``. Default: the first four.
   * - ``--merge-reports OUT BASE...``
     - Merge the JSON and JUnit reports of several runs, such as shards, into one set

:doc:`../generate_report/generate_report_doc` describes the files.

Checking and changing action files
----------------------------------

These run no actions.

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Flag
     - Meaning
   * - ``--lint PATH``
     - Report mistakes in a file or directory: unknown commands, wrong or missing arguments, legacy names, hard-coded
       URLs. A warning gives exit status 1.
   * - ``--validate FILE``, ``--validate_dir DIR``
     - Check only the shape of the files
   * - ``--format PATH``
     - Rewrite files in the standard layout. With ``--format-check``, change nothing and exit with 1 when a file would
       change.
   * - ``--migrate PATH``
     - Replace legacy command names. With ``--migrate-dry-run``, only report them.
   * - ``--list-commands``
     - Print every command
   * - ``--list-plugins``
     - Print the installed command plugins
   * - ``--export-schema FILE``
     - Write the JSON schema of action files for your editor
   * - ``--export-command-reference FILE``
     - Write a Markdown table of every command
   * - ``--init DIR``
     - Write a starter project (:doc:`../create_project/create_project_doc`)
   * - ``--agent-task FILE``
     - Run a local browser agent task (:doc:`../integrations/local_agent_doc`)

Paths given to ``--lint``, ``--format``, ``--init``, ``--export-schema``, ``--export-command-reference``, ``--report``,
``--merge-reports`` and ``--config`` must lie inside the working directory. Any other path is refused and nothing is
written.

Project configuration
---------------------

Defaults can live in ``webrunner.toml``, or in the ``[tool.webrunner]`` table of ``pyproject.toml``, in the working
directory. ``--config FILE`` names another file and ``--no-config`` reads none. A flag wins over the file.

.. code-block:: toml

    # webrunner.toml
    env = "staging"
    backend = "selenium"
    fail_fast = true
    isolate_files = true
    retries = 1
    retry_backoff = 0.5
    failure_screenshot_dir = "artifacts/failures"
    failure_bundle_dir = "artifacts/bundles"
    report = "reports/run"
    ledger = ".webrunner/ledger.json"
    parallel = 4
    parallel_mode = "process"
    tag = ["smoke"]
    exclude_tag = ["sub-flow"]
    locators = ["locators.json"]
    plugins = ["my_checks"]

    [vars]
    base = "${ENV.BASE_URL}"
    user = "alice"

``env_dir`` is the only key not shown. ``retries``, ``retry_backoff`` and ``failure_screenshot_dir`` have no flag. An
unknown key or a value of the wrong type stops the run with ``ProjectConfigError`` before anything starts.

``--isolate-files`` cannot be combined with the thread or async mode, and ``--step`` cannot be combined with any
parallel run.

Output directory set by TestPioneer
-----------------------------------

TestPioneer starts WebRunner with the environment variable ``TEST_PIONEER_ARTIFACT_DIR``. Reports with a relative name
are then written below that directory. An absolute name is used as given.
