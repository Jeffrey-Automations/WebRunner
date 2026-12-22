Test record
===========

The test record is the list of browser calls a run made. Every report is built from it.

Recording is off by default. ``--report`` on the command line turns it on. Otherwise turn it on before the actions
you want in the report:

.. code-block:: python

    from je_web_runner import test_record_instance

    test_record_instance.set_record_enable(True)
    # ... run actions ...
    for record in test_record_instance.test_record_list:
        print(record["function_name"], record["program_exception"])

    test_record_instance.clean_record()

In an action file:

.. code-block:: json

    [["WR_set_record_enable", {"set_enable": true}]]

What is recorded
----------------

Every call of the Selenium and Playwright wrappers is recorded, whether it comes from an action file or from Python, and
so is every command of an async run.

A command that does not go through a wrapper leaves no record: ``WR_assert_var``, ``WR_fail``, the HTTP and database
commands, most library audits, and a command name that does not exist. When one of them fails, the failure is in the
output, in the result of ``execute_action`` and in the exit status, but **not in the reports**. ``WR_assert_title`` is
recorded only as the call that read the title. In CI, go by the exit status and not by the report alone.

What a record contains
----------------------

.. code-block:: python

    {
        "function_name": "webdriver wrapper to_url",
        "local_param": {"url": "https://example.com"},
        "time": "2026-12-22 12:00:00",
        "program_exception": "None",
    }

.. list-table::
   :header-rows: 1
   :widths: 28 72

   * - Field
     - Meaning
   * - ``function_name``
     - The wrapper and the method that ran, such as ``webdriver wrapper to_url``
   * - ``local_param``
     - Its arguments
   * - ``time``
     - When it finished
   * - ``program_exception``
     - The error as text, or the text ``"None"`` when it passed
   * - ``handled_exception``
     - Only present when the test dealt with the failure itself, for example in ``WR_try`` with ``on_error``. Such a
       record counts as passed.

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Member of ``test_record_instance``
     - Use
   * - ``set_record_enable(set_enable=True)``
     - Turn recording on or off
   * - ``test_record_list``
     - The records so far
   * - ``clean_record()``
     - Remove all records
   * - ``init_record``
     - Whether recording is on
