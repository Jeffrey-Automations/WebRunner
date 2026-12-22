Browser options
===============

Start arguments
---------------

Pass the browser's own command-line arguments as ``options``:

.. code-block:: python

    from je_web_runner import get_webdriver_manager

    manager = get_webdriver_manager("chrome", options=["--headless=new", "--window-size=1920,1080"])

.. code-block:: json

    [["WR_new_driver", {"webdriver_name": "chrome", "options": ["--headless=new"]}]]

.. list-table::
   :header-rows: 1
   :widths: 36 64

   * - Chromium argument
     - Effect
   * - ``--headless=new``
     - No visible window. For Firefox, use ``-headless``.
   * - ``--window-size=1920,1080``
     - Window size
   * - ``--incognito``
     - Private window
   * - ``--disable-dev-shm-usage``
     - Needed in containers with a small ``/dev/shm``
   * - ``--no-sandbox``
     - Needed when Chromium runs as root or in some containers. It turns off a security feature, so use it only there.

Other start settings
--------------------

``get_webdriver_manager``, ``new_driver``, ``set_driver`` and ``WR_new_driver`` also take:

.. list-table::
   :header-rows: 1
   :widths: 28 72

   * - Parameter
     - Meaning
   * - ``experimental_options``
     - A dict of Chromium settings, such as ``{"prefs": {"download.default_directory": "/tmp"}}``. Other browsers raise.
   * - ``extension_paths``
     - A list of extension files to load
   * - ``enable_bidi``
     - ``True`` turns on W3C BiDi, which console, network and mock commands need
   * - ``install_driver``
     - ``True`` (default) downloads the driver with ``webdriver-manager``. ``False`` leaves it to Selenium Manager, or to
       a driver that is already on ``PATH``.

An open browser
---------------

Start Chrome with ``--remote-debugging-port=9222``, then attach to it:

.. code-block:: python

    from je_web_runner import webdriver_wrapper_instance

    webdriver_wrapper_instance.attach_to_existing_browser("127.0.0.1:9222")

The command is ``WR_attach_to_existing_browser``. Any program on the machine can control a browser that has this port
open, so do not use it with your everyday profile.

Building an options object
--------------------------

These return a Selenium ``Options`` object, for code that starts the driver itself:

.. code-block:: python

    from je_web_runner import set_webdriver_options_argument
    from je_web_runner.webdriver.webdriver_with_options import set_webdriver_options_capability_wrapper

    options = set_webdriver_options_argument("chrome", ["--headless=new"])
    options = set_webdriver_options_capability_wrapper("chrome", {"acceptInsecureCerts": True})

``get_desired_capabilities(name)`` returns the basic capabilities of a browser, for a Selenium Grid.
``get_desired_capabilities_keys()`` lists the names: ``firefox``, ``chrome``, ``edge`` and ``safari``.
