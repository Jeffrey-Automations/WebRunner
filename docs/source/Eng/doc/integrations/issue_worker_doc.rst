Issue worker
============

The issue worker takes GitHub or Jira issues, lets a local model write a change in an isolated copy of the repository, runs
the checks and opens a pull request. A person reviews and merges it. The worker never merges and never closes an issue.

It works only for the WebRunner repository itself, with ``dev`` as the target branch.

.. contents:: On this page
   :local:
   :depth: 1

Setting up
----------

You need Git, `Podman <https://podman.io>`_, and `Ollama <https://ollama.com>`_ with a local model. Set
``OLLAMA_NO_CLOUD=1`` and restart Ollama.

#. Build the container image. It is the only step that downloads something:

   .. code-block:: bash

       podman build -f docker/IssueWorker.Containerfile -t localhost/webrunner-issue-worker:local .

#. Copy ``examples/issue-worker.example.json`` to ``issue-worker.json`` and fill in the model and the bot accounts. Leave out
   the ``jira_*`` fields to use GitHub alone.
#. Put the tokens in the environment variables that the file names, ``GITHUB_TOKEN`` and ``JIRA_API_TOKEN`` for example. The
   file itself contains no token. GitHub needs write access to contents, issues and pull requests.
#. Create the labels ``automation-ready``, ``automation-running``, ``automation-review``, ``automation-needs-info``,
   ``automation-failed`` and ``automation-cancelled`` on GitHub.
#. Check everything:

   .. code-block:: bash

       python -m je_web_runner.issue_worker doctor --config issue-worker.json --platform

Running
-------

Give an open issue without an assignee the label ``automation-ready``. Then:

.. code-block:: bash

    python -m je_web_runner.issue_worker run --config issue-worker.json --dry-run
    python -m je_web_runner.issue_worker run --config issue-worker.json
    python -m je_web_runner.issue_worker watch --config issue-worker.json

.. list-table::
   :header-rows: 1
   :widths: 24 76

   * - Command
     - Use
   * - ``run``
     - Work on one issue. ``--dry-run`` only lists the issues.
   * - ``watch``
     - Look for issues every 60 seconds. The first Ctrl-C finishes the current issue, the second one stops at once.
   * - ``stop``
     - Tell a running ``watch`` to finish
   * - ``status``
     - The saved jobs and why they wait
   * - ``health``
     - Whether ``watch`` is alive: exit code 0 healthy, 1 degraded, 2 stopped
   * - ``doctor``
     - Check Git, Podman, Ollama and, with ``--platform``, the accounts. It changes nothing.
   * - ``retry --issue jira:WR-123``
     - Try a failed issue again. Restore the label ``automation-ready`` first.
   * - ``retry-review --issue github:123``
     - Continue with the review comments of a pull request. Restore ``automation-review`` first.
   * - ``metrics``
     - Results so far. ``--since-hours`` and ``--issue`` limit them, ``--report`` writes JSON and HTML.

``doctor``, ``health`` and ``metrics`` accept ``--json``.

What happens to an issue
------------------------

#. The worker saves the title, description and comments, and assigns the issue to the bot.
#. With ``requirements_enabled``, the model first writes a summary, acceptance criteria and open questions. If something
   important is unclear, the issue gets ``automation-needs-info`` and the work stops.
#. The checks run on the unchanged code, so that later failures can be told apart.
#. The model reads files and proposes patches. After each round the checks run again, at most two rounds.
#. The worker creates the commit and the pull request, and adds a comment to the issue.

The worker reads the issue again before every step. If a person changes the text, takes over the issue or removes the label,
the work is cancelled. If the worker crashes, it continues where it was.

Labels ``automation-manual`` and ``automation-blocked`` keep an issue from being taken. Labels such as ``priority:high`` or
``p1`` put it earlier in the queue.

Review comments
---------------

With ``review_enabled``, the worker also works on the comments to its own pull requests. It reads:

* reviews that request changes or comment, on the current commit
* discussion comments that begin with ``/webrunner fix``
* failed checks

Only people with write access to the repository are heard. Each round adds a commit to the same branch, at most three rounds.
The worker stops when someone else pushes to the branch.

What protects your machine
--------------------------

* The model has no shell. It can read files, search text, propose patches and ask for the checks you configured.
* The work happens in a separate clone. Your working copy is not touched.
* Checks run in a container without network and without your credentials, as a normal user.
* Patches may change source, tests, documentation and examples only. Workflows, lock files, versions and release settings
  are protected, and tests may not be removed or skipped. Files that pytest or Python loads by itself, such as
  ``conftest.py``, cannot be added or changed, and a test file cannot declare pytest plugins or hooks.
* A check that had nothing to look at is reported as ``not run``, not as passed.
* The access token never reaches the model, the container, Git's settings or the reports.

Passing checks do not prove that the change does what the issue asks. That is what the review is for.

Settings
--------

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Setting
     - Meaning (default)
   * - ``state_dir``, ``model``, ``github_bot``
     - Required: where the jobs are stored, the model, the bot's login
   * - ``jira_url``, ``jira_projects``, ``jira_bot``
     - Jira site, allowed projects, the bot's account ID
   * - ``github_token_env``, ``jira_email_env``, ``jira_token_env``
     - Names of the environment variables (``GITHUB_TOKEN``, ``JIRA_EMAIL``, ``JIRA_API_TOKEN``)
   * - ``timeout``, ``max_tools``, ``repair_rounds``
     - Limits for one issue (3600 seconds, 100 steps, 2 rounds)
   * - ``max_files``, ``max_lines``
     - Limits for one change (20 files, 1000 lines)
   * - ``checks``
     - The commands that must pass (unit tests, flake8, bandit, mypy)
   * - ``requirements_enabled``
     - Clarify the issue first (``false``)
   * - ``review_enabled``, ``max_review_rounds``
     - Answer review comments (``false``, 3 rounds)
   * - ``priority_labels``, ``queue_aging_per_hour``
     - Points for each label, and for each hour of waiting (5)
   * - ``poll_seconds``, ``review_poll_seconds``
     - Time between two looks (60 seconds)
   * - ``browser_scenarios``
     - Browser checks. The container starts your server, and a fixed :doc:`agent task <local_agent_doc>` must succeed.
       See ``examples/issue-worker-browser.example.json``.

Starting it with Windows
------------------------

.. code-block:: powershell

    .\scripts\issue_worker_task.ps1 -Action Install -Config .\issue-worker.json
    .\scripts\issue_worker_task.ps1 -Action Start -Config .\issue-worker.json
    .\scripts\issue_worker_task.ps1 -Action Status -Config .\issue-worker.json

This creates a scheduled task that runs ``watch`` while you are signed in. It uses ``.venv\Scripts\python.exe`` of the
repository, or the one given with ``-Python``. Before ``-Action Remove``, run the ``stop`` command and wait for the task to end.
Ollama and Podman must be started separately.

From Python and MCP
-------------------

.. code-block:: python

    from je_web_runner.api.orchestration import IssueWorker, IssueWorkerConfig

    worker = IssueWorker(IssueWorkerConfig.load("issue-worker.json"))
    try:
        worker.run_once()
    finally:
        worker.close()

The MCP tools ``webrunner_issue_enqueue``, ``webrunner_issue_status`` and ``webrunner_issue_metrics`` use the settings file
named by ``WEBRUNNER_ISSUE_CONFIG``. They do not start the worker. Restart the MCP server after you change the file.

Testing the real thing
----------------------

``scripts/verify_issue_worker.py`` tests the worker with your model and real containers, against local stand-ins for GitHub and
Jira. Set ``WEBRUNNER_ISSUE_MODEL`` and ``WEBRUNNER_ISSUE_IMAGE``. It includes a run of 24 hours; ``--soak-hours 0`` leaves that
out.
