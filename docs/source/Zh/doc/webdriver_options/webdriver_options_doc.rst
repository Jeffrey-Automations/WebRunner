瀏覽器選項
==========

啟動引數
--------

以 ``options`` 傳入瀏覽器本身的命令列引數：

.. code-block:: python

    from je_web_runner import get_webdriver_manager

    manager = get_webdriver_manager("chrome", options=["--headless=new", "--window-size=1920,1080"])

.. code-block:: json

    [["WR_new_driver", {"webdriver_name": "chrome", "options": ["--headless=new"]}]]

.. list-table::
   :header-rows: 1
   :widths: 36 64

   * - Chromium 引數
     - 作用
   * - ``--headless=new``
     - 不顯示視窗。Firefox 請用 ``-headless``。
   * - ``--window-size=1920,1080``
     - 視窗大小
   * - ``--incognito``
     - 無痕視窗
   * - ``--disable-dev-shm-usage``
     - 在 ``/dev/shm`` 很小的容器中需要
   * - ``--no-sandbox``
     - 以 root 執行 Chromium 或在某些容器中需要。它會關閉一項安全功能，請只在這些情況使用。

其他啟動設定
------------

``get_webdriver_manager``、``new_driver``、``set_driver`` 與 ``WR_new_driver`` 也接受：

.. list-table::
   :header-rows: 1
   :widths: 28 72

   * - 參數
     - 說明
   * - ``experimental_options``
     - Chromium 設定的 dict，例如 ``{"prefs": {"download.default_directory": "/tmp"}}``。其他瀏覽器會拋出例外。
   * - ``extension_paths``
     - 要載入的擴充功能檔案清單
   * - ``enable_bidi``
     - ``True`` 會啟用 W3C BiDi，主控台、網路與模擬指令需要它
   * - ``install_driver``
     - ``True`` （預設）以 ``webdriver-manager`` 下載驅動程式。``False`` 則交給 Selenium Manager，或使用已在 ``PATH`` 中的驅動程式。

使用已開啟的瀏覽器
------------------

以 ``--remote-debugging-port=9222`` 啟動 Chrome，再連接上去：

.. code-block:: python

    from je_web_runner import webdriver_wrapper_instance

    webdriver_wrapper_instance.attach_to_existing_browser("127.0.0.1:9222")

對應的指令是 ``WR_attach_to_existing_browser``。這個連接埠開啟時，機器上的任何程式都能控制瀏覽器，所以請勿用於日常使用的設定檔。

建立選項物件
------------

以下函式回傳 Selenium 的 ``Options`` 物件，供自行啟動 driver 的程式使用：

.. code-block:: python

    from je_web_runner import set_webdriver_options_argument
    from je_web_runner.webdriver.webdriver_with_options import set_webdriver_options_capability_wrapper

    options = set_webdriver_options_argument("chrome", ["--headless=new"])
    options = set_webdriver_options_capability_wrapper("chrome", {"acceptInsecureCerts": True})

``get_desired_capabilities(name)`` 回傳瀏覽器的基本 capabilities，供 Selenium Grid 使用。``get_desired_capabilities_keys()`` 列出名稱：``firefox``、``chrome``、
``edge`` 與 ``safari``。
