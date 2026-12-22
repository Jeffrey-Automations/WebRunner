Log file
========

WebRunner writes warnings and errors to ``~/.je_web_runner/logs/WEBRunner.log``.

.. list-table::
   :header-rows: 1
   :widths: 34 66

   * - Environment variable
     - Effect
   * - ``WEBRUNNER_LOG_DIR``
     - Write ``WEBRunner.log`` in this directory
   * - ``WEBRUNNER_LOG_PATH``
     - Write to this file. It wins over ``WEBRUNNER_LOG_DIR``.

Set them before Python starts. A relative path starts at the working directory. To turn the file off, set
``WEBRUNNER_LOG_PATH`` to the null device: ``/dev/null``, or ``NUL`` on Windows.

.. code-block:: text

    2026-12-22 12:00:00,000 | 4242 | je_web_runner | ERROR | WebDriverWrapper find_element failed: ...

The columns are the time, the process, the logger, the level and the message.

* The file is created when there is something to write, not when WebRunner is imported.
* Several processes can write to the same file.
* When a process opens a file larger than 10 MB, the old one is renamed to ``WEBRunner.log.1``.
* If the file cannot be opened, WebRunner warns once and continues without it.
* A logged action has its passwords, tokens, cookies and ``Authorization`` headers replaced by ``***MASKED***``, and so
  has what a run prints. The result that ``execute_action`` returns is not changed. Passing ``${ENV.NAME}`` keeps a
  secret out of the action file as well.

Your own messages
-----------------

.. code-block:: python

    from je_web_runner import web_runner_logger

    web_runner_logger.warning("custom message")
