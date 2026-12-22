Starting a project
==================

The starter workspace
---------------------

.. code-block:: bash

    webrunner --init my_tests

writes:

.. code-block:: text

    my_tests/
    ├── actions/sample.json              # a sample action file
    ├── .webrunner/action-schema.json    # JSON schema for your editor
    ├── .webrunner/drivers.json          # template for pinned driver versions
    ├── .webrunner/ledger.json           # empty run ledger
    ├── .githooks/pre-commit             # checks action files before a commit
    ├── .github/workflows/webrunner.yml  # GitHub Actions workflow
    ├── .gitignore
    └── README.md

The directory must lie inside the working directory. Files that already exist are kept. From Python, use
``init_workspace``:

.. code-block:: python

    from je_web_runner.utils.bootstrapper import init_workspace

    init_workspace("my_tests")

The Python-script template
--------------------------

``create_project_dir`` is the older template. It writes sample action files and the Python scripts that run them:

.. code-block:: python

    from je_web_runner import create_project_dir

    create_project_dir(project_path=".", parent_name="WebRunner")

.. code-block:: text

    WebRunner/
    ├── keyword/
    │   ├── keyword1.json          # opens Firefox and resizes the window
    │   ├── keyword2.json          # opens a page and types into a field
    │   └── bad_keyword_1.json     # loads a package the executor refuses
    └── executor/
        ├── executor_one_file.py   # runs keyword1.json
        ├── executor_folder.py     # runs every file in keyword/
        └── executor_bad_file.py   # runs bad_keyword_1.json, which fails

.. list-table::
   :header-rows: 1
   :widths: 25 25 50

   * - Parameter
     - Default
     - Meaning
   * - ``project_path``
     - the working directory
     - Where the project directory is created
   * - ``parent_name``
     - ``"WebRunner"``
     - The name of the project directory

Existing files with these names are overwritten.
