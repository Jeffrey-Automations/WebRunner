MCP server
==========

The MCP server lets an AI client, such as Claude Code or Claude Desktop, write, check and run action files. It speaks the
`Model Context Protocol <https://modelcontextprotocol.io>`_ over standard input and output.

.. contents:: On this page
   :local:
   :depth: 1

Connecting a client
-------------------

The server is started by the client, with ``webrunner-mcp`` or ``python -m je_web_runner.mcp_server``.

**Claude Code**, for all your projects:

.. code-block:: bash

    claude mcp add --scope user webrunner -- python -m je_web_runner.mcp_server

For one project, put this in ``.mcp.json`` in its root. **Claude Desktop** uses the same block in
``claude_desktop_config.json``, which is in ``~/Library/Application Support/Claude/`` on macOS and in
``%APPDATA%/Claude/`` on Windows.

.. code-block:: json

    {
      "mcpServers": {
        "webrunner": {
          "command": "python",
          "args": ["-m", "je_web_runner.mcp_server"]
        }
      }
    }

Use the full path of the Python that has WebRunner installed when the client does not find it. Restart the client. In
Claude Code, ``/mcp`` shows whether the server is connected.

What to ask for
---------------

* "Lint ``actions/login.json`` and fix what it reports."
* "Open example.com in headless Chrome, and write an action file that checks the title."
* "Rate the locators in this action list, and suggest better ones for those below 60."
* "Translate this file to Playwright."

The browser stays open between calls until ``WR_quit_all`` runs, so a client can work step by step.

Tools
-----

The server registers 31 tools.

.. list-table::
   :header-rows: 1
   :widths: 44 56

   * - Tool
     - Use
   * - **Running**
     -
   * - ``webrunner_run_actions``
     - Run an action list in a real browser
   * - ``webrunner_run_action_files``
     - Run action files from disk
   * - ``webrunner_list_commands``
     - List every command of the executor, 1203 of them
   * - **Writing and checking**
     -
   * - ``webrunner_lint_action``, ``webrunner_lint_action_file``
     - Find mistakes in a list or a file
   * - ``webrunner_validate_action``
     - Check the structure of a list or document
   * - ``webrunner_format_actions``
     - The standard layout
   * - ``webrunner_locator_strength``, ``webrunner_score_action_locators``
     - Rate locators from 0 to 100
   * - ``webrunner_parse_markdown``, ``webrunner_render_template``
     - Actions from plain text or from a template
   * - ``webrunner_pom_from_html``
     - A Page Object from HTML
   * - ``webrunner_translate_backend``
     - Strict translation between Selenium and Playwright
   * - ``webrunner_translate_actions_to_playwright``, ``webrunner_translate_python_to_playwright``
     - A simpler rewrite, for a result you will edit
   * - **Results**
     -
   * - ``webrunner_cluster_failures``, ``webrunner_compute_trend``
     - Group failures; pass rate over time
   * - ``webrunner_summary_markdown``, ``webrunner_a11y_diff``
     - A pull request summary; new accessibility violations
   * - ``webrunner_validate_response``
     - Compare JSON with a schema
   * - ``webrunner_scan_pii``, ``webrunner_redact_pii``
     - Find or remove personal data in text
   * - **CI**
     -
   * - ``webrunner_diff_shard``, ``webrunner_partition_shard``, ``webrunner_render_k8s``
     - Choose changed files, split files, write Kubernetes Jobs
   * - **Local agent** (:doc:`../integrations/local_agent_doc`)
     -
   * - ``webrunner_observe_page``, ``webrunner_agent_step``, ``webrunner_run_agent``
     - Look at the page, do one step, run a whole task
   * - **Issue worker** (:doc:`../integrations/issue_worker_doc`)
     -
   * - ``webrunner_issue_enqueue``, ``webrunner_issue_status``, ``webrunner_issue_metrics``
     - Queue an issue, read the jobs, read the history

The run tools return ``stdout``, the ``record`` of results, and ``failed`` with the actions that failed. ``isError`` is true
when there is any.

Resources and prompts
---------------------

.. list-table::
   :header-rows: 1
   :widths: 44 56

   * - Name
     - Contents
   * - ``webrunner://commands``
     - The command reference
   * - ``webrunner://commands/{name}``
     - One command: signature, description, and whether the server refuses it
   * - ``webrunner://schema/action``
     - The JSON schema of action files
   * - ``webrunner://guide/action-language``
     - A guide to writing action files
   * - Prompt ``write_action_file``
     - Takes ``goal`` and an optional ``start_url``
   * - Prompt ``fix_failing_action_file``
     - Takes ``action_json`` and ``failure_text``
   * - Prompt ``explain_action_file``
     - Takes ``action_json``

Security
--------

The client acts on text it has read, and a web page may contain instructions meant for it. The run tools therefore refuse
these commands, also inside nested lists and files:

* loading packages
* opening the script gate again
* controlling the desktop (``WR_ac_*``, except ``WR_ac_available`` and ``WR_ac_list_commands``)
* library commands that contact a host named in an argument, or start a local process, and ``WR_lighthouse_run``

Ordinary browser commands are allowed, JavaScript included. Connect the server only to clients you trust, and do not use it
with a browser profile that is signed in to anything important.

Two environment variables change this. Set them in ``env`` of the server's entry:

.. list-table::
   :header-rows: 1
   :widths: 44 56

   * - Variable
     - Effect
   * - ``WEBRUNNER_MCP_ALLOW_UNSAFE_COMMANDS=1``
     - Allow the refused commands
   * - ``WEBRUNNER_MCP_ROOT=<directory>``
     - Read and write files only inside this directory. The temporary directory stays writable. Files that the browser or
       Playwright's own process writes are not covered.

Your own tools
--------------

.. code-block:: python

    from je_web_runner.mcp_server import McpServer, build_browser_tools, build_default_tools
    from je_web_runner.mcp_server.server import Tool, serve_stdio

    def echo(arguments):
        return {"echo": arguments["text"]}

    server = McpServer()
    for tool in build_default_tools() + build_browser_tools():
        server.register(tool)
    server.register(Tool(
        name="my_echo",
        description="Echo a text.",
        input_schema={
            "type": "object",
            "properties": {"text": {"type": "string"}},
            "required": ["text"],
        },
        handler=echo,
    ))
    serve_stdio(server=server)

Save it as a file, and give that file to the client instead of ``-m je_web_runner.mcp_server``. The server checks the
arguments against ``input_schema`` before it calls the handler. To report a failure, raise, or return
``ToolResult(value, is_error=True)``.

Problems
--------

.. list-table::
   :header-rows: 1
   :widths: 38 62

   * - Symptom
     - What to do
   * - The client lists no tools
     - Start the server by hand. It should wait for input and not end. Then check the path of Python in the client's
       settings.
   * - A tool returns ``isError``
     - The text of the result has the reason. An action failed, or a command was refused.
   * - Printed text is missing
     - Output of the actions is in ``stdout`` of the result, and everything else goes to stderr

Protocol versions
-----------------

The server supports the stateless version ``2026-07-28`` and the versions with a handshake from ``2024-11-05`` to
``2025-11-25``. A client that asks for an unknown version in the handshake is offered ``2025-11-25``.
