Callbacks
=========

``callback_executor`` runs a command and then calls a Python function of yours.

.. code-block:: python

    from je_web_runner import callback_executor

    def on_loaded():
        print("page loaded")

    callback_executor.callback_function(
        trigger_function_name="WR_to_url",
        callback_function=on_loaded,
        url="https://example.com",
    )

``WR_to_url`` runs first with ``url``, then ``on_loaded`` is called. The return value is that of the command, not of
the callback.

Passing arguments to the callback
---------------------------------

.. code-block:: python

    def on_done(message):
        print(message)

    # keyword arguments, the default
    callback_executor.callback_function(
        "WR_quit_all", on_done,
        callback_function_param={"message": "all browsers closed"},
    )

    # positional arguments
    callback_executor.callback_function(
        "WR_quit_all", on_done,
        callback_function_param=["all browsers closed"],
        callback_param_method="args",
    )

.. list-table::
   :header-rows: 1
   :widths: 30 22 48

   * - Parameter
     - Type
     - Meaning
   * - ``trigger_function_name``
     - ``str``
     - The command to run
   * - ``callback_function``
     - callable
     - Called after the command
   * - ``callback_function_param``
     - ``dict``, ``list`` or ``None``
     - The callback's arguments
   * - ``callback_param_method``
     - ``str``
     - ``"kwargs"`` (default) or ``"args"``
   * - ``**kwargs``
     -
     - The command's arguments

When something fails
--------------------

The callback executor does not raise. If the command is unknown, or the command or the callback fails, it prints the
error to stderr and returns ``None``. The callback is not called after a failed command. To handle errors yourself,
use ``execute_one`` and call your function after it.

Which commands can be a trigger
-------------------------------

The callback executor has its own command table, ``callback_executor.event_dict``. It holds the core Selenium commands,
every ``WR_pw_*`` command, and the report commands, but not all commands of the action executor. For the others, use
``WR_execute_action`` as the trigger, which runs any action list.

An allowed package can be added with ``package_manager.add_package_to_callback_executor``
(:doc:`../package_manager/package_manager_doc`).
