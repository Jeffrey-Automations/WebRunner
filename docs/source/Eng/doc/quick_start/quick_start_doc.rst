Quick start
===========

There are two ways to write a test: as an action file, or in Python. Both use the same commands underneath, and
you can mix them.

An action file
--------------

Save this as ``hello.json``:

.. code-block:: json

    [
      ["WR_new_driver", {"webdriver_name": "chrome", "options": ["--headless=new"]}],
      ["WR_to_url", {"url": "https://www.selenium.dev/selenium/web/web-form.html"}],
      ["WR_assert_title", {"value": "Web form"}],
      ["WR_find_element_by", {"selector": "#my-text-id"}],
      ["WR_element_input", {"input_value": "hello"}],
      ["WR_element_submit"],
      ["WR_wait_for_element", {"selector": "#message"}],
      ["WR_capture", {"name": "message", "action": ["WR_element_inner_text"]}],
      ["WR_assert_var", {"var": "message", "op": "eq", "value": "Received!"}],
      ["WR_quit_all"]
    ]

Run it:

.. code-block:: bash

    webrunner -e hello.json --report hello

The command prints each action with its result and writes ``hello.html``, ``hello_junit.xml`` and the JSON and XML
reports. It exits with status 1 when an action failed. ``python -m je_web_runner`` takes the same flags.

Remove ``"options"`` to watch the browser work.

The same steps in Python
------------------------

.. code-block:: python

    from je_web_runner import TestObject, get_webdriver_manager, web_element_wrapper

    manager = get_webdriver_manager("chrome", options=["--headless=new"])
    browser = manager.webdriver_wrapper

    browser.to_url("https://www.selenium.dev/selenium/web/web-form.html")
    browser.find_element(TestObject("#my-text-id", "css selector"))
    web_element_wrapper.input_to_element("hello")
    web_element_wrapper.submit()

    browser.wait_for_element("#message")
    print(web_element_wrapper.inner_text())     # Received!

    manager.quit()

``find_element`` makes the element it found the current one, and ``web_element_wrapper`` acts on the current
element.

Actions from Python
-------------------

.. code-block:: python

    from je_web_runner import execute_action, execute_files, execute_one

    results = execute_action([
        ["WR_new_driver", {"webdriver_name": "chrome"}],
        ["WR_to_url", {"url": "https://example.com"}],
    ])
    title = execute_one(["WR_get_title"])     # returns the value, raises when the action fails
    execute_one(["WR_quit_all"])

    execute_files(["hello.json"])

``execute_action`` records a failure and continues with the next action. ``execute_one`` raises.

Typing and clicking
-------------------

Find an element, then act on it:

.. code-block:: json

    [
      ["WR_find_element_by", {"selector": "#user"}],
      ["WR_element_input", {"input_value": "alice"}],
      ["WR_find_element_by", {"selector": "button[type=submit]"}],
      ["WR_element_click"],
      ["WR_wait_for_url", {"pattern": "/dashboard", "timeout": 10}]
    ]

Prefer waiting for something you can name, such as ``WR_wait_for_element``, ``WR_wait_for_url`` or
``WR_wait_for_title``, over ``WR_sleep``.

On Playwright
-------------

.. code-block:: bash

    pip install playwright
    python -m playwright install chromium
    webrunner -e hello.json --backend playwright

The file is translated before it runs. See :doc:`../backends/backends_doc`.

Next
----

* :doc:`../create_project/create_project_doc`: start a project with a sample, a schema and a CI workflow.
* :doc:`../action_executor/action_executor_doc`: variables, conditions, loops, setup and teardown.
* :doc:`../cli/cli_doc`: tags, parallel runs, shards and reports.
