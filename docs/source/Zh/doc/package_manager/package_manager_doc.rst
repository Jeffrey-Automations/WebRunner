載入套件
========

``WR_add_package_to_executor`` 會匯入一個 Python 套件，並把它的函式、內建函式與類別註冊成指令，名稱為
``<套件>_<成員>``。例如載入 ``math`` 之後，``math_sqrt`` 就是一個指令。

先允許套件
----------

動作檔若能載入 ``os`` 或 ``subprocess``，就能執行任何東西。所以在執行動作檔的程式允許之前，WebRunner 會拒絕所有
套件：

.. code-block:: python

    from je_web_runner import execute_action
    from je_web_runner.utils.executor.action_executor import executor

    executor.allow_packages("math")      # 連同子模組

    execute_action([
        ["WR_add_package_to_executor", ["math"]],
        ["math_sqrt", [16]],
    ])

* 被拒絕的套件不會匯入，動作會以 ``WebRunnerExecuteException`` 失敗。
* ``executor.set_allow_arbitrary_packages(True)`` 允許所有套件。只有動作檔全都是你自己寫的時候才使用。
* 這兩個函式都不是指令，所以動作檔無法替自己開放權限。

只需要幾個自己的函式時，``add_command_to_executor`` 更簡單，也不需要開放權限
（:doc:`../action_executor/action_executor_doc`）。

在 Python 中使用
----------------

.. code-block:: python

    from je_web_runner.utils.package_manager.package_manager_class import package_manager

    package_manager.allow_packages("math")
    package_manager.add_package_to_executor("math")
    package_manager.add_package_to_callback_executor("math")

.. list-table::
   :header-rows: 1
   :widths: 45 55

   * - 方法
     - 用途
   * - ``allow_packages(*packages)``
     - 允許套件與其子模組
   * - ``set_allow_arbitrary_packages(enabled)``
     - 允許或拒絕未列出的套件
   * - ``add_package_to_executor(package)``
     - 把套件成員加入動作執行器
   * - ``add_package_to_callback_executor(package)``
     - 加入回呼執行器
   * - ``check_package(package)``
     - 匯入並回傳套件，未安裝時回傳 ``None``。這個方法不檢查權限。

指令外掛
--------

要在多個專案間共用指令，請發佈成可安裝的套件，並設定 entry point：

.. code-block:: toml

    # 外掛的 pyproject.toml
    [project.entry-points."je_web_runner.commands"]
    my_checks = "my_package.webrunner_commands:COMMANDS"

``COMMANDS`` 是從 ``WR_*`` 名稱對應到函式的 dict，或回傳這種 dict 的函式。安裝外掛並不會載入它，需要在執行測試時指名：

* ``webrunner --plugin my_checks``
* 專案設定中的 ``plugins = ["my_checks"]``
* ``je_web_runner.utils.package_manager.entry_point_commands`` 的 ``load_command_plugins(["my_checks"])``

``webrunner --list-plugins`` 會印出已安裝的外掛。外掛若重複既有的指令名稱，會被拒絕。
