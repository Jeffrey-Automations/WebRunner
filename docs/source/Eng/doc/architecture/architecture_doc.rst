How WebRunner works
===================

Every action, whether it comes from a file, the command line, Python, the TCP server or an MCP client, goes through
one executor. The executor looks the command name up in a table and calls the function behind it.

.. mermaid::

   flowchart LR
     subgraph Input
       FILE["Action files"]
       PY["Python"]
       TCP["TCP server"]
       MCP["MCP server"]
     end
     EXE["Executor<br/>event_dict"]
     subgraph Backends
       SEL["Selenium"]
       PW["Playwright"]
       APM["Appium"]
       LIB["Libraries<br/>HTTP, database, audits"]
     end
     REC["Test record"]
     OUT["Reports, dashboards,<br/>notifications"]
     FILE --> EXE
     PY --> EXE
     TCP --> EXE
     MCP --> EXE
     EXE --> SEL
     EXE --> PW
     EXE --> APM
     EXE --> LIB
     SEL --> REC
     PW --> REC
     APM --> REC
     REC --> OUT

What happens to one action
--------------------------

.. mermaid::

   flowchart LR
     IN["Action"] --> GATE["Command gates"]
     GATE --> VAR["Replace ${name}"]
     VAR --> CALL["Call the function"]
     CALL -- ok --> REC["Store the result"]
     CALL -- fails --> RETRY{"Retries left?"}
     RETRY -- yes --> CALL
     RETRY -- no --> DIAG["Screenshot, bundle, trace"]
     DIAG --> REC

1. The gates refuse commands that the host program has closed, such as scripts.
2. Placeholders such as ``${name}`` in the arguments are replaced. The command name never is.
3. The function is called. When it fails and a retry policy is set, it is called again.
4. The result or the error is stored. Calls to the browser are also added to the test record, which the reports are made
   from. After a failure the executor writes the screenshot, bundle or trace that is turned on.
5. The next action runs, unless fail-fast is on.

Command names
-------------

The prefix of a command says what it drives:

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Prefix
     - Drives
   * - ``WR_``
     - Selenium, or no browser at all
   * - ``WR_element_``
     - The current Selenium element
   * - ``WR_pw_``
     - Playwright
   * - ``WR_apw_``
     - Playwright in an async run
   * - ``WR_appium_``
     - Appium
   * - ``WR_http_``, ``WR_db_``
     - HTTP requests and databases
   * - ``WR_ac_``
     - The desktop, through AutoControl
   * - ``WR_<library>_``
     - A helper library, on the browser that is open

Where the code lives
--------------------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Path
     - Contents
   * - ``je_web_runner/__init__.py``
     - The public names
   * - ``je_web_runner/webdriver/``, ``element/``, ``manager/``
     - The Selenium and Playwright wrappers
   * - ``je_web_runner/utils/executor/``
     - The executor and the command table
   * - ``je_web_runner/utils/<library>/``
     - One directory per helper library
   * - ``je_web_runner/api/``
     - The libraries grouped by theme
   * - ``je_web_runner/mcp_server/``, ``action_lsp/``
     - The MCP server and the language server

``docs/reference/utils_index.md`` in the repository describes every library in one line. ``architecture.md`` in
the repository root covers extension points and the contracts with other projects.
