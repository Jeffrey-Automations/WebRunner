Examples
========

The ``examples/`` directory of the repository has scripts and action files you can run. Run them from the repository root.

.. list-table::
   :header-rows: 1
   :widths: 38 62

   * - File
     - Shows
   * - ``quick_smoke.json``
     - A short action file
   * - ``intro/checkout.json``
     - The shop test of the introduction video, with its page ``intro/shop.html``
   * - ``flow/suite.json``
     - Variables, blocks, ``setup`` and ``teardown``, and calls to the files in ``flow/steps/``
   * - ``google_search.py``
     - Closing a cookie banner and reading results
   * - ``form_submit.py``
     - Filling a form automatically and comparing the browser's state before and after
   * - ``smart_wait_demo.py``
     - Waiting for a single-page application, and measuring memory growth
   * - ``counting_stars.py``, ``rescue_me.py`` (and ``.json``)
     - Opening a video site and playing a song
   * - ``fanout_demo.py``
     - HTTP checks in parallel, without a browser
   * - ``pii_redact_demo.py``
     - Finding and removing personal data in text, without a browser
   * - ``agent_form.json``, ``agent_search.json``, ``agent_iframe.json``
     - Tasks for the local agent, with the pages in ``agent_demo/`` (:doc:`../integrations/local_agent_doc`)
   * - ``managed_readonly_review.py``
     - A managed browser session that becomes read-only
   * - ``ci/webrunner-shards.yml``
     - A GitHub Actions workflow with shards and merged reports (:doc:`../ci/ci_doc`)
   * - ``issue-worker.example.json``, ``issue-worker-browser.example.json``
     - Settings of the issue worker (:doc:`../integrations/issue_worker_doc`)

Scripts that open public sites can stop working when the site changes.

To run the test of the introduction video, serve its page in one terminal:

.. code-block:: bash

    python -m http.server 8000 --bind 127.0.0.1 --directory examples/intro

Run the file in another one. The second command adds a delivery fee, so the check of the total fails:

.. code-block:: bash

    webrunner -e examples/intro/checkout.json --report checkout
    webrunner -e examples/intro/checkout.json --report checkout --var "shop=http://127.0.0.1:8000/shop.html?fee=2"

The libraries by theme
----------------------

``je_web_runner.api`` groups the helper libraries by theme, so that you do not need to know where each one lives:

.. code-block:: python

    from je_web_runner.api import networking, quality, security

:doc:`../api_reference/api_reference` lists the themes.
