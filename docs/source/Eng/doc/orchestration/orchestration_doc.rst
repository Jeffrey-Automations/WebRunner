Parallel and distributed runs
=============================

Which way to choose
-------------------

.. list-table::
   :header-rows: 1
   :widths: 44 56

   * - You want to
     - Use
   * - Run files at the same time on one machine
     - ``--parallel N --parallel-mode process``
   * - Run many light files in one browser
     - ``--parallel N --parallel-mode async``
   * - Split a run over several machines
     - ``--shard INDEX/TOTAL`` (:doc:`../ci/ci_doc`)
   * - Drive several browsers in one test
     - ``WR_new_driver`` more than once (:doc:`../webdriver_manager/webdriver_manager_doc`)
   * - Run browsers on other machines
     - ``WR_start_remote_driver`` with a Selenium Grid (:doc:`../backends/backends_doc`)
   * - Repeat only what failed
     - ``--ledger FILE``, then ``--rerun-failed FILE``

The default parallel mode, ``thread``, shares one set of browser wrappers between all files. Do not use it for files that
open a browser.

Order and dependencies
----------------------

.. code-block:: json

    {
      "meta": {"tags": ["checkout"], "depends_on": ["login.json"]},
      "webdriver_wrapper": [["WR_to_url", {"url": "https://example.com/cart"}]]
    }

A file runs after the files it depends on, which are given by file name. When one of them fails, the file is skipped and
counts as failed. In a parallel run, files run level by level.

Async runs
----------

``--parallel-mode async`` starts one headless Chromium and gives each file its own browser context. The files are then
separate users, with their own cookies, storage and tabs. Playwright is required.

.. code-block:: json

    [
      ["WR_apw_goto", {"url": "https://example.com"}],
      ["WR_apw_assert_title", {"expected": "Example Domain"}]
    ]

* ``WR_apw_*`` commands act in the file's own context: navigation, clicks, input, reading text, assertions, waits, tabs,
  screenshots and WebSocket messages.
* Other ``WR_*`` commands run in a worker thread, with the usual gates and retries. They share the process's one set of
  wrappers, as in the ``thread`` mode.

From Python:

.. code-block:: python

    import asyncio

    from je_web_runner.utils.async_executor import AsyncExecutor

    async def main():
        async with AsyncExecutor(headless=True) as runner:
            record, failed = await runner.run([["WR_apw_goto", {"url": "https://example.com"}]])
            print(failed)

    asyncio.run(main())

``run_many(lists, concurrency=4)`` runs several lists at the same time.

Finding flaky tests
-------------------

A ledger holds the result of every file in every run:

.. code-block:: python

    from je_web_runner.utils.run_ledger.flaky import flaky_paths

    print(flaky_paths("ledger.json", min_runs=3))     # files that both passed and failed

Helpers for orchestration
-------------------------

All of these are in ``je_web_runner.utils``.

.. list-table::
   :header-rows: 1
   :widths: 48 52

   * - Function or class
     - Use
   * - ``multi_user.matrix.run_for_users(actions, user_setups)``
     - Run the same actions as several users and compare the steps
   * - ``ab_run.ab_runner.run_ab(actions, setup_a, setup_b)``
     - Run the same actions in two environments and compare
   * - ``fanout.run_fan_out(tasks, max_workers)``
     - Run Python callables in parallel, with the duration and outcome of each
   * - ``pipeline.load_pipeline(source)``, ``pipeline.pipeline.run_pipeline(pipeline, runner)``
     - Stages that run one after another and can stop the rest
   * - ``scheduler.cron_runner.ScheduledRunner``
     - Run callables at fixed intervals
   * - ``watch_mode.watch_loop(directory, on_change)``
     - Call a function when files change
   * - ``event_bus.EventBus(log_path)``
     - Messages between shards that share a directory
   * - ``throttler.throttler.throttle(name)``
     - Limit how many shards use a service at the same time
   * - ``sharding.diff_shard.select_for_changed(paths, base_ref)``
     - Keep only the files changed in git
   * - ``test_filter.name_filter.filter_paths(paths, include, exclude)``
     - Choose files by regular expression
   * - ``k8s_runner.manifest.render_job_yaml(config)``
     - Kubernetes manifests with one Job per shard. Pass your own ``image`` in ``ShardJobConfig``.
   * - ``process_supervisor.supervisor.ProcessSupervisor().kill_orphans()``
     - Stop browser drivers that were left running. It stops every matching driver on the machine that is not in
       ``protected_pids``.
   * - ``process_supervisor.supervisor.with_watchdog(func, timeout_seconds)``
     - Give a function a time limit
   * - ``action_templates.render_template(name, parameters)``
     - Ready-made steps: ``login_basic``, ``accept_cookies``, ``switch_locale``, ``close_modal``
   * - ``browser_pool.pool.BrowserPool(factory, size)``
     - Keep started browsers ready for use
