Loading packages
================

``WR_add_package_to_executor`` imports a Python package and registers its functions, built-ins and classes as commands
named ``<package>_<member>``. After loading ``math``, for example, ``math_sqrt`` is a command.

Allow a package first
---------------------

An action file that could load ``os`` or ``subprocess`` could run anything. WebRunner therefore refuses every package
until the program that runs the file allows it:

.. code-block:: python

    from je_web_runner import execute_action
    from je_web_runner.utils.executor.action_executor import executor

    executor.allow_packages("math")      # and its submodules

    execute_action([
        ["WR_add_package_to_executor", ["math"]],
        ["math_sqrt", [16]],
    ])

* A refused package is not imported. The action fails with ``WebRunnerExecuteException``.
* ``executor.set_allow_arbitrary_packages(True)`` allows every package. Use it only when you wrote all the action files
  yourself.
* Neither function is a command, so an action file cannot allow a package for itself.

For a few functions of your own, ``add_command_to_executor`` is simpler and needs no permission
(:doc:`../action_executor/action_executor_doc`).

In Python
---------

.. code-block:: python

    from je_web_runner.utils.package_manager.package_manager_class import package_manager

    package_manager.allow_packages("math")
    package_manager.add_package_to_executor("math")
    package_manager.add_package_to_callback_executor("math")

.. list-table::
   :header-rows: 1
   :widths: 45 55

   * - Method
     - Use
   * - ``allow_packages(*packages)``
     - Allow packages and their submodules
   * - ``set_allow_arbitrary_packages(enabled)``
     - Allow or refuse packages that are not listed
   * - ``add_package_to_executor(package)``
     - Add a package's members to the action executor
   * - ``add_package_to_callback_executor(package)``
     - Add them to the callback executor
   * - ``check_package(package)``
     - Import a package and return it, or ``None`` when it is not installed. This does not ask for permission.

Command plugins
---------------

To share commands between projects, publish them as an installable package with an entry point:

.. code-block:: toml

    # pyproject.toml of the plugin
    [project.entry-points."je_web_runner.commands"]
    my_checks = "my_package.webrunner_commands:COMMANDS"

``COMMANDS`` is a dict from ``WR_*`` names to functions, or a function that returns one. Installing a plugin does not load
it. Name it where you run the tests:

* ``webrunner --plugin my_checks``
* ``plugins = ["my_checks"]`` in the project configuration
* ``load_command_plugins(["my_checks"])`` from ``je_web_runner.utils.package_manager.entry_point_commands``

``webrunner --list-plugins`` prints the installed ones. A plugin that repeats an existing command name is refused.
