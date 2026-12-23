Browsers and the manager
========================

``get_webdriver_manager`` starts a browser and returns the manager, which keeps track of every browser you started.

.. code-block:: python

    from je_web_runner import get_webdriver_manager

    manager = get_webdriver_manager("chrome", options=["--headless=new"])
    manager.webdriver_wrapper.to_url("https://example.com")
    manager.quit()

In an action file, use ``WR_new_driver`` and ``WR_quit_all``.

There is one manager in a process. Every call of ``get_webdriver_manager`` starts another browser and returns that same
manager.

Several browsers
----------------

.. code-block:: python

    manager = get_webdriver_manager("chrome")     # index 0
    manager.new_driver("firefox")                 # index 1, now the current one

    manager.change_webdriver(0)
    manager.webdriver_wrapper.to_url("https://example.com")

    manager.change_webdriver(1)
    manager.webdriver_wrapper.to_url("https://example.org")

    manager.quit()

The wrapper always acts on the current browser. The current element is not changed by a switch, so find an element again
after switching.

Methods
-------

.. list-table::
   :header-rows: 1
   :widths: 34 26 40

   * - Method
     - Command
     - Use
   * - ``new_driver(webdriver_name, options=None, **kwargs)``
     - ``WR_new_driver``
     - Start a browser and make it the current one
   * - ``change_webdriver(index_of_webdriver)``
     - ``WR_change_index_of_webdriver``
     - Make another browser the current one
   * - ``close_current_webdriver()``
     -
     - End the current browser and forget it. Choose another with ``change_webdriver`` afterwards.
   * - ``close_choose_webdriver(webdriver_index)``
     -
     - The same for a browser given by index. The indexes after it move down by one.
   * - ``webdriver_wrapper.quit()``
     - ``WR_quit_current``
     - End the current browser and forget the saved test objects. The other browsers keep their indexes.
   * - ``quit()``
     - ``WR_quit_all``
     - End all browsers and forget the saved test objects

``new_driver`` accepts the arguments of ``set_driver``, such as ``experimental_options`` and ``enable_bidi``
(:doc:`../webdriver_options/webdriver_options_doc`).

.. list-table::
   :header-rows: 1
   :widths: 34 66

   * - Attribute
     - Contents
   * - ``webdriver_wrapper``
     - The :doc:`WebDriver wrapper <../webdriver_wrapper/webdriver_wrapper_doc>`
   * - ``webdriver_element``
     - The :doc:`element wrapper <../web_element/web_element_doc>`
   * - ``current_webdriver``
     - The Selenium driver itself, or ``None``
