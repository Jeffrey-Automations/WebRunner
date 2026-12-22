Local browser agent
===================

The agent runs a task in its own browser and checks the result itself. The task says where to start, what to do and how to
recognise success. The steps can be fixed, or a local model can choose them. No cloud service is used.

.. contents:: On this page
   :local:
   :depth: 1

Run the examples
----------------

Serve the example pages from the repository root:

.. code-block:: bash

    python -m http.server 8000 --bind 127.0.0.1 --directory examples/agent_demo

Run a task in another terminal:

.. code-block:: bash

    python -m je_web_runner --agent-task examples/agent_search.json --report results/search

The exit code is 0 only when every success condition holds. ``--report`` writes ``results/search.agent.json`` and
``results/search.agent.html``. Screenshots of failures are in ``results/search.agent-artifacts``. No other option can be
combined with ``--agent-task``.

A task
------

.. code-block:: json

    {
      "goal": "Search locally and extract the answer",
      "start_url": "http://127.0.0.1:8000/index.html",
      "steps": [
        {"kind": "click", "selector": "#search"},
        {"kind": "fill", "selector": "#query", "value": "book"},
        {"kind": "click", "selector": "#find"}
      ],
      "extract": {"answer": "#answer"},
      "success": [
        {"kind": "url_contains", "value": "/details.html"},
        {"kind": "extracted_equals", "key": "answer", "value": "42"}
      ]
    }

.. list-table::
   :header-rows: 1
   :widths: 26 74

   * - Field
     - Meaning
   * - ``goal``, ``start_url``, ``success``
     - Required. ``start_url`` is a full HTTP or HTTPS address.
   * - ``steps``
     - The actions, for the ``steps`` planner
   * - ``extract``
     - Names and selectors of texts to read
   * - ``backend``
     - ``selenium`` (default) or ``playwright``
   * - ``planner``, ``model``
     - ``steps`` (default), or ``ollama`` with the name of a model
   * - ``max_steps``, ``timeout``, ``action_timeout``
     - 25 steps, 300 seconds in total, 15 seconds for each action
   * - ``headless``
     - ``true`` by default
   * - ``allowed_env``
     - Names of environment variables the task may use

.. list-table::
   :header-rows: 1
   :widths: 26 74

   * - Success condition
     - Holds when
   * - ``url_contains``
     - The address contains ``value``
   * - ``visible``
     - ``selector`` is visible
   * - ``text_contains``
     - The text of ``selector`` (the whole page by default) contains ``value``
   * - ``extracted_equals``
     - The extracted text ``key`` equals ``value``

The actions are ``navigate``, ``click``, ``fill``, ``select``, ``check``, ``scroll``, ``wait``, ``extract`` and ``done``.
Selectors are CSS. ``frame`` chooses an iframe. ``docs/reference/webrunner-agent-schema.json`` is the full schema.

A failed action is not repeated. The run also stops when the same action is chosen three times on an unchanged page.

From Python
-----------

.. code-block:: python

    import json
    from pathlib import Path

    from je_web_runner.api.ai import run_agent

    task = json.loads(Path("examples/agent_search.json").read_text(encoding="utf-8"))
    report = run_agent(task, artifact_dir="results/search-artifacts")
    print(report.status, report.extracted)

Run one agent at a time in a process.

Let a local model choose the steps
----------------------------------

#. Install `Ollama <https://ollama.com>`_ and a model that fits your machine.
#. Set ``OLLAMA_NO_CLOUD=1`` and restart Ollama. The agent refuses to run while Ollama's cloud features are on.
#. In the task, set ``"planner": "ollama"`` and ``"model"`` to the installed name, and leave out ``steps``.

The model sees the goal, the conditions, a shortened view of the page and the last steps. It returns one action at a time.
It cannot declare success: only the conditions decide. It cannot run JavaScript, load packages or use the desktop.

Secrets
-------

Write ``${ENV.NAME}`` as a value and list ``NAME`` in ``allowed_env``. The value is inserted just before the action, and is
hidden in reports and from the model. Screenshots of failures hide form fields and known secrets.

With MCP
--------

``webrunner_run_agent`` runs a task, ``webrunner_observe_page`` describes the open page, and ``webrunner_agent_step`` does one
action. Over MCP a task is limited to 100 steps, 300 seconds and 15 seconds for each action. Set
``WEBRUNNER_AGENT_ALLOWED_ENV`` in the server's environment to the variable names a task may use, separated by commas.

Managed browser session
-----------------------

``ManagedBrowserSession`` is a building block for programs that let something else choose the actions. It is a headless
Chromium, driven by Playwright, that can reach only the sites you name:

.. code-block:: python

    from je_web_runner.api.ai import AgentAction, BrowserOriginPolicy, ManagedBrowserSession

    policy = BrowserOriginPolicy(("https://example.com",))
    with ManagedBrowserSession.open(policy) as session:
        session.perform(AgentAction(kind="navigate", value="https://example.com/"))
        print(session.text("p"))

* All traffic goes through a proxy that checks every request and redirect against the policy.
* Service workers, downloads, pop-ups and dialogs are blocked. An unexpected one ends the session.
* ``text``, ``read_value`` and ``link`` return complete values up to 8,000 characters, or refuse. Passwords, file fields and
  hidden fields are never returned.
* ``open_download`` reads a file of up to 16 MiB, and ``upload`` sets up to 4 MiB on a file field. Neither takes a path on
  your disk.
* ``freeze_readonly`` closes the network for good and returns a view that can only read the page.
  ``examples/managed_readonly_review.py`` shows it.

It limits what the browser can reach. It does not isolate the browser from the operating system.
