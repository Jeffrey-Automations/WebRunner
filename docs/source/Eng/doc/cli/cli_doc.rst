CLI Usage
=========

Overview
--------

WebRunner can be executed directly from the command line using the ``je_web_runner`` module.
Installing the package also installs the console scripts ``webrunner`` and
``web_runner``, which take the same flags and give the same output and exit
codes, so ``webrunner -e actions.json`` equals ``python -m je_web_runner -e
actions.json`` (``pipx run --spec je_web_runner webrunner`` works too).

Commands
--------

**Execute a single JSON action file:**

.. code-block:: bash

    python -m je_web_runner -e actions.json
    python -m je_web_runner --execute_file actions.json

**Execute all JSON files in a directory:**

.. code-block:: bash

    python -m je_web_runner -d ./actions/
    python -m je_web_runner --execute_dir ./actions/

**Execute a JSON action string directly:**

.. code-block:: bash

    python -m je_web_runner --execute_str '[["WR_get_webdriver_manager", {"webdriver_name": "chrome"}], ["WR_quit"]]'

Command Reference
-----------------

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Flag
     - Short
     - Description
   * - ``--execute_file``
     - ``-e``
     - Execute a single JSON action file
   * - ``--execute_dir``
     - ``-d``
     - Execute all JSON files in a directory
   * - ``--execute_str``
     -
     - Execute a JSON action string directly

JSON File Format
----------------

The JSON file should contain an array of action lists:

.. code-block:: json

    [
        ["WR_get_webdriver_manager", {"webdriver_name": "chrome"}],
        ["WR_to_url", {"url": "https://example.com"}],
        ["WR_quit"]
    ]

.. note::

   On Windows, the ``--execute_str`` option may require double JSON parsing
   due to shell escaping. WebRunner handles this automatically.

Error Handling
--------------

If no arguments are provided, WebRunner raises a ``WebRunnerExecuteException``.
All errors are printed to stderr and the process exits with code 1.

A failed action does not stop its list: the remaining actions run, and so do the remaining files of
``-d``. Once everything has run, the process exits with code 1 and prints
``error: N action(s) or file(s) failed`` when anything failed, and with code 0 otherwise.

Run Settings
------------

``--var NAME=VALUE`` sets a variable the action files read as ``${NAME}``; it is
repeatable, and ``VALUE`` is read as JSON when it parses as JSON (``3``, ``true``,
``[1, 2]``), else it is the text. ``--env NAME`` loads ``.env.NAME`` (from
``--env-dir``, default the working directory) before the run, for ``${ENV.KEY}``.

``--dataset FILE`` (a ``.csv`` or ``.json`` file, anywhere) makes every file that
has no ``meta.dataset`` of its own run once per row, reading the row as
``${ROW.column}``.

``--locators FILE`` (repeatable) loads a locator file before the run: a JSON object of
``name: {"by": ..., "value": ...}``. Action files then find those elements by name with
the recorded-name commands of either backend. ``WR_load_locators`` does the same from
inside an action file.

``--fail-fast`` skips the actions of a file after its first failed one
(``meta.teardown`` still runs), and in a ``-d`` run does not start the files after
the first failed one; the number of files left out goes to stderr. In the thread
and process pools the files already running finish, and the ones not started are
left out. ``--parallel-mode async`` runs every file.

Files that declare ``meta.depends_on`` run in dependency order. With ``--parallel``
above 1 (or ``--parallel-mode async``) they run level by level: every file of a
level depends only on files of earlier levels, and a level is one batch for the
pool. A file whose dependency failed is skipped and counts as failed.

Project Configuration
---------------------

Defaults for a run can live in ``webrunner.toml``, or in the ``[tool.webrunner]``
table of ``pyproject.toml``, in the working directory. A flag wins over the file,
the file over the built-in default; without a file nothing changes.
``--config FILE`` names another file and ``--no-config`` reads none. The file must lie
inside the working directory; a path outside it is refused.

.. code-block:: toml

    # webrunner.toml (in pyproject.toml the same keys go under [tool.webrunner])
    env = "staging"                 # load .env.staging before the run
    fail_fast = true
    retries = 1
    retry_backoff = 0.5
    failure_screenshot_dir = "artifacts/failures"
    failure_bundle_dir = "artifacts/bundles"
    isolate_files = true
    report = "reports/run"
    ledger = ".webrunner/ledger.json"
    parallel = 4
    parallel_mode = "process"
    exclude_tag = ["sub-flow"]

    [vars]
    base = "${ENV.BASE_URL}"
    user = "alice"

``vars`` become variables (``--var`` wins for the same name). ``locators`` is a list
of locator files loaded before the run (``--locators`` adds to it). ``report``,
``ledger``, ``parallel``, ``parallel_mode``, ``tag`` and ``exclude_tag`` replace
the defaults of the flags of the same name. ``env``, ``env_dir``, ``fail_fast``,
``retries``, ``retry_backoff`` and ``failure_screenshot_dir`` set the executor up
before the first action, in every worker of ``--parallel-mode process`` too. An
unknown key or a value of the wrong type raises ``ProjectConfigError`` before
anything runs. A ``pyproject.toml`` without the table, or one that cannot be
parsed, is not a configuration and is ignored.

Failure bundles
---------------

``--failure-bundle DIR`` (``failure_bundle_dir`` in the project configuration,
``executor.set_failure_bundle_dir`` from Python) writes one zip for every action that fails:
the action, the error text, the file it came from and, when a browser is open, a screenshot
and the page's HTML. The record of the failed action names the zip. The action is stored as
it is written, with ``${placeholders}`` not replaced; the error text, the screenshot and
the HTML show whatever the run produced, so treat a bundle like a log. An action that was
only skipped (fail-fast) or not run (``--step``, ``q``) writes no bundle and no failure
screenshot.

Isolating files
---------------

By default the files of a run share the executor's variables and the table of saved
locators, so a file can pass only because an earlier one left something behind.
``--isolate-files`` (``isolate_files`` in the project configuration) gives every file its
own: it starts with what the run set up (``--var``, the configuration, ``--locators``) and
what it sets or saves ends with it. A file called with ``WR_call_file`` still shares with
its caller, and the browser is not part of it: a driver one file leaves open is open for the
next. It applies to sequential runs and inside the workers of ``--parallel-mode process``;
it is refused with the thread pool and ``--parallel-mode async``, where files share one
process at the same time.

Choosing the backend
--------------------

``--backend playwright`` (or ``selenium``; ``backend`` in the project configuration) translates every
action file into that backend's commands before it runs: the file's actions, the actions inside
blocks, ``meta.setup`` / ``meta.teardown`` and the files reached through ``WR_call_file``. Commands
that drive neither browser pass through. A file holding a command that has no faithful equivalent
is refused as a whole, before any of its actions runs, and the message lists each such command
with its place and the reason; with ``-d`` the other files still run and the exit code is 1.
See :doc:`../backends/backends_doc` for what translates.

Stepping
--------

``--step`` installs a stepper that pauses before every top-level action of a list and at
every ``WR_breakpoint``. At a pause: ``n`` (or Enter) runs the action and pauses before the
next, ``c`` continues until a ``WR_breakpoint``, ``v`` shows the variables (values cut at 100
characters), ``q`` stops and records the remaining actions as not run. Actions inside a
block run with their block. When the console is closed the run continues without pausing.
Without ``--step``, ``WR_breakpoint`` does nothing and returns ``false``. ``--step`` is
refused together with ``--parallel`` above 1 or ``--parallel-mode async``.

Command Plugins
---------------

``--plugin NAME`` (repeatable) loads an installed command plugin: an entry point of the
group ``je_web_runner.commands`` whose value is a dict of ``WR_*`` name to function, or a
function returning one. ``plugins = [...]`` in the project configuration does the same, and
``--list-plugins`` prints the installed names. Nothing is loaded because it is installed,
no action command can load a plugin, and a plugin that repeats an existing command name is
refused. The commands are loaded in every worker of ``--parallel-mode process`` too.

Tools
-----

These flags run no action file and can be combined with the others:

* ``--lint PATH`` lints one action file, or every ``.json`` file below a
  directory, and prints ``path: severity [rule] location: message``. A warning
  exits 1; information does not.
* ``--list-commands`` prints every registered ``WR_*`` command, one per line.
* ``--init DIR`` writes the starter workspace of ``utils/bootstrapper`` into
  ``DIR``; existing files are kept.
* ``--format PATH`` rewrites one action file, or every ``.json`` file below a
  directory, in the canonical layout and prints the files it changed. With
  ``--format-check`` nothing is written and a file that would change exits 1.
* ``--export-schema FILE`` writes the JSON schema of action files (command
  names, and for the keyword form of an action the argument names its
  command takes, the required ones and loose types);
  ``--export-command-reference FILE`` writes the Markdown table of every
  ``WR_*`` command. Both reflect the commands registered in this installation.

The targets of ``--lint`` and ``--format``, the directory of ``--init`` and the file of
``--export-schema`` must lie inside the working directory; a path outside it is refused with an error and nothing is written.

Reports
-------

``--report BASE`` writes the JSON, HTML, XML and JUnit reports after the run. ``BASE`` must lie
inside the working directory. They are built from the
test records, so the flag turns recording on before anything runs, in the workers of
``--parallel-mode process`` too; an action file does not need ``WR_set_record_enable``.

``--report-format LIST`` chooses which reports are written: ``json``, ``html``, ``xml``,
``junit`` (these four when the flag is absent), ``allure`` (result files in
``BASE_allure/``) and ``interactive`` (``BASE_interactive.html``).

The JUnit report has one ``<testsuite>`` per action file, named after the file. A step's
``time`` is the time since the step before it in the same file and a suite's ``time`` its
last step minus its first, both from the records' timestamps. Steps recorded outside any
file (``--execute_str``) are one suite called ``webrunner`` with time 0.

``--merge-reports OUT BASE [BASE ...]`` merges the ``_success.json``, ``_failure.json`` and
``_junit.xml`` reports of the given base names, for example one per ``--shard``, into the
same three files under ``OUT``. JSON entries are renumbered in input order; a JUnit suite
name that repeats gets the input's name appended. The input base names must lie inside
the working directory; a name outside it is refused.

Running Under TestPioneer
-------------------------

TestPioneer starts a runner with ``TEST_PIONEER_ARTIFACT_DIR`` set to the directory that run's
output belongs in. A report asked for under a relative name (JSON, XML, HTML, JUnit, Allure,
interactive HTML, and ``generate_all_reports``) is then written below that directory, and the
folders it needs are created. An absolute name, and a name that would leave the directory, are
used as given. Without the variable nothing changes.

Local agent tasks
-----------------

``--agent-task task.json --report results/task`` runs a verified local task.
See :doc:`../integrations/local_agent_doc`.
