Exceptions
==========

Every exception WebRunner defines for its core is a ``WebRunnerException``. They are in
``je_web_runner.utils.exception.exceptions``.

.. code-block:: python

    from je_web_runner import get_webdriver_manager
    from je_web_runner.utils.exception.exceptions import WebRunnerException

    try:
        get_webdriver_manager("netscape")
    except WebRunnerException as error:
        print(error)

.. list-table::
   :header-rows: 1
   :widths: 42 58

   * - Exception
     - Raised when
   * - ``WebRunnerException``
     - The base class
   * - ``WebRunnerExecuteException``
     - An action, an action list or the arguments of a run are not valid, or ``execute_one`` ran an action that failed
   * - ``WebRunnerAssertException``
     - An assertion did not hold
   * - ``WebRunnerWebDriverNotFoundException``
     - The browser name is not known
   * - ``WebRunnerWebDriverIsNoneException``
     - A command needs a browser and none was started
   * - ``WebRunnerOptionsWrongTypeException``
     - The browser options have the wrong type
   * - ``WebRunnerArgumentWrongTypeException``
     - A browser argument is not text
   * - ``WebRunnerAddCommandException``
     - A command could not be registered
   * - ``WebRunnerJsonException``
     - A JSON file could not be found, read or written
   * - ``WebRunnerGenerateJsonReportException``
     - There are no records to make a report from. A subclass of ``WebRunnerJsonException``.
   * - ``WebRunnerHTMLException``
     - The HTML report could not be made
   * - ``XMLException``, ``XMLTypeException``
     - An XML document could not be read, or its source type is unknown
   * - ``CallbackExecutorException``
     - The callback executor got an unknown command or argument mode

Errors of Selenium and Playwright pass through unchanged. Each library in ``je_web_runner.utils`` has its own exception,
such as ``HttpAssertionError``; the :doc:`API reference <../api_reference/api_reference>` names them.

In action files
---------------

``execute_action`` does not raise when an action fails. It stores the error text as the action's result. ``execute_one``
raises ``WebRunnerExecuteException`` with the original error as ``__cause__``. To deal with a failure inside a file, use
``WR_try`` (:doc:`../action_executor/action_executor_doc`).
