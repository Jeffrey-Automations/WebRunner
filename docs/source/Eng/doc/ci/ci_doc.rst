Running in CI
=============

``webrunner`` exits with status 1 when a test failed, so any CI system can run it. This page covers pytest, GitHub
Actions, a container image, and splitting a run over several machines.

.. contents:: On this page
   :local:
   :depth: 1

pytest
------

WebRunner installs a pytest plugin that makes each action file a test. It does nothing until a project names its
directories:

.. code-block:: toml

    [tool.pytest.ini_options]
    webrunner_action_paths = ["actions"]

or, for one run, ``pytest --webrunner-actions actions``. The test for ``actions/login.json`` is called
``actions/login.json::login``.

* The test fails when an action failed, and lists the failed actions with their errors.
* ``meta`` works as it does on the command line. Each test has its own variables.
* ``meta.tags`` become markers, so ``pytest -m smoke`` works. Every action file also has the marker ``webrunner``.
* ``meta.skip`` skips the test with its reason.
* ``--webrunner-fail-fast`` stops each file at its first failed action.

JSON files that are not action files are ignored. A file that exists only to be called with ``WR_call_file`` becomes a
test as well when it lies below one of the paths. Keep such files elsewhere, or give them ``meta.skip``.

GitHub Actions
--------------

The repository is itself an action. It installs WebRunner and runs a directory of action files:

.. code-block:: yaml

    - uses: actions/checkout@<commit sha>
    - uses: Jeffrey-Automations/WebRunner@<commit sha>
      with:
        actions-dir: actions
        report: reports/run

.. list-table::
   :header-rows: 1
   :widths: 24 20 56

   * - Input
     - Default
     - Meaning
   * - ``actions-dir``
     - required
     - Directory of action files
   * - ``python-version``
     - ``3.12``
     - Python to set up. Empty uses the one already on the runner.
   * - ``channel``
     - ``stable``
     - ``dev`` installs ``je_web_runner_dev``
   * - ``package-version``
     - newest
     - An exact version
   * - ``report``
     - none
     - Report base name. The files are uploaded as an artifact.
   * - ``report-format``
     - ``json,html,xml,junit``
     - As ``--report-format``
   * - ``shard``
     - none
     - As ``--shard``
   * - ``parallel``, ``parallel-mode``
     - none
     - As the flags of the same name
   * - ``tag``, ``exclude-tag``
     - none
     - As the flags of the same name
   * - ``fail-fast``
     - ``false``
     - ``true`` passes ``--fail-fast``
   * - ``extra-args``
     - none
     - More flags, separated by spaces. A value cannot contain a space.
   * - ``artifact-name``
     - chosen for you
     - Name of the uploaded artifact

The outputs are ``exit-code`` and ``artifact-name``. The action runs on Linux and Windows runners and uses the browser
that is installed there. Start it headless: ``"options": ["--headless=new"]``.

Failed tests can appear as annotations on the pull request. After the JUnit report is written:

.. code-block:: python

    from je_web_runner.utils.ci_annotations.github_annotations import emit_from_junit_xml

    emit_from_junit_xml("reports/run_junit.xml")

Splitting a run
---------------

Give every machine one shard, then merge the reports:

.. code-block:: bash

    webrunner -d actions/ --shard 1/4 --report reports/shard1     # machine 1
    webrunner -d actions/ --shard 2/4 --report reports/shard2     # machine 2, and so on

    webrunner --merge-reports reports/all reports/shard1 reports/shard2 reports/shard3 reports/shard4

``examples/ci/webrunner-shards.yml`` is a complete GitHub Actions workflow that does this.

Run only the tests a change can affect with ``--changed-since origin/main``.

Container image
---------------

Every stable release is published as an image with Chromium, its driver and ``webrunner``:

.. code-block:: bash

    docker run --rm --shm-size=1g -v "$PWD:/work" ghcr.io/jeffrey-automations/webrunner-runner -d actions --report reports/run

* ``latest`` is the newest stable release. Every release also has its own tag, such as ``:0.0.99``: use it where runs must
  stay the same. The image is built for ``amd64``.

* The container runs as user 65532 in ``/work``. The mounted directory must be writable for it. On Linux,
  ``--user "$(id -u):$(id -g)"`` is an easy way.
* Start the browser with ``"install_driver": false`` and the options ``--headless=new``, ``--no-sandbox`` and
  ``--disable-dev-shm-usage``.

The Kubernetes helper ``ShardJobConfig`` uses this image unless you pass another one.

Build it yourself for another version or platform. BuildKit is required:

.. code-block:: bash

    docker build -f docker/Runner.Containerfile --build-arg WEBRUNNER_PACKAGE=je_web_runner_dev -t webrunner-runner docker

Selenium Grid
-------------

``docker/docker-compose.yml`` starts a Selenium Grid 4 with a hub, a Chrome node and a Firefox node.
``docker/.env.example`` lists the settings. Connect to it with ``WR_start_remote_driver``
(:doc:`../backends/backends_doc`).
