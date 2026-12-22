==============
English manual
==============

Read the first two chapters to write and run tests. The later chapters are for looking things up.

.. raw:: html

    <video controls preload="none" width="100%" poster="../_static/intro/poster_en.png" aria-label="WebRunner introduction">
      <source src="../_static/intro/intro_en.mp4" type="video/mp4">
    </video>

The video lasts 70 seconds and has captions but no sound. Its test and page are in ``examples/intro/``
(:doc:`doc/cookbook/cookbook_doc`).

.. contents:: Chapters
   :local:
   :depth: 1

.. _eng-getting-started:

Chapter 1: Getting started
==========================

Install WebRunner, run a first test, and see how the parts fit together.

.. toctree::
    :maxdepth: 2
    :caption: Getting started

    doc/installation/installation_doc.rst
    doc/quick_start/quick_start_doc.rst
    doc/create_project/create_project_doc.rst
    doc/architecture/architecture_doc.rst

.. _eng-actions:

Chapter 2: Action files
=======================

The JSON action language, assertions, callbacks, the test record, and adding your own commands.

.. toctree::
    :maxdepth: 2
    :caption: Action files

    doc/action_executor/action_executor_doc.rst
    doc/assertion/assertion_doc.rst
    doc/callback_function/callback_function_doc.rst
    doc/test_record/test_record_doc.rst
    doc/package_manager/package_manager_doc.rst

.. _eng-running:

Chapter 3: Running tests
========================

The command line, CI, parallel and sharded runs, and the TCP server.

.. toctree::
    :maxdepth: 2
    :caption: Running tests

    doc/cli/cli_doc.rst
    doc/ci/ci_doc.rst
    doc/orchestration/orchestration_doc.rst
    doc/socket_driver/socket_driver_doc.rst

.. _eng-reporting:

Chapter 4: Reports and diagnostics
==================================

What a run writes, and how to find out why it failed.

.. toctree::
    :maxdepth: 2
    :caption: Reports and diagnostics

    doc/generate_report/generate_report_doc.rst
    doc/observability/observability_doc.rst
    doc/logging/logging_doc.rst
    doc/exception/exception_doc.rst

.. _eng-core-wrappers:

Chapter 5: Python wrappers
==========================

The Selenium wrappers for tests written in Python.

.. toctree::
    :maxdepth: 2
    :caption: Python wrappers

    doc/webdriver_manager/webdriver_manager_doc.rst
    doc/webdriver_wrapper/webdriver_wrapper_doc.rst
    doc/webdriver_options/webdriver_options_doc.rst
    doc/web_element/web_element_doc.rst
    doc/test_object/test_object_doc.rst

.. _eng-backends:

Chapter 6: Browser backends
===========================

Selenium and Playwright compared, mobile sessions, and access to browser internals.

.. toctree::
    :maxdepth: 2
    :caption: Backends

    doc/backends/backends_doc.rst
    doc/browser_internals/browser_internals_doc.rst

.. _eng-quality:

Chapter 7: Testing libraries
============================

Helpers for quality, security, data and APIs, and a tour of the specialised modules.

.. toctree::
    :maxdepth: 2
    :caption: Testing libraries

    doc/quality_security/quality_security_doc.rst
    doc/data_auth_api/data_auth_api_doc.rst
    doc/tooling/tooling_doc.rst
    doc/specialized_modules/specialized_modules_doc.rst

.. _eng-integrations:

Chapter 8: Integrations
=======================

Recorder, editors, notifications, desktop control, MCP clients, and local agents.

.. toctree::
    :maxdepth: 2
    :caption: Integrations

    doc/integrations/integrations_doc.rst
    doc/mcp_claude/mcp_claude_doc.rst
    doc/integrations/local_agent_doc.rst
    doc/integrations/issue_worker_doc.rst

.. _eng-reference:

Chapter 9: Examples and reference
=================================

.. toctree::
    :maxdepth: 2
    :caption: Reference

    doc/cookbook/cookbook_doc.rst
    doc/api_reference/api_reference.rst
