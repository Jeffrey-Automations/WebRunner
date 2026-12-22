瀏覽器與管理器
==============

``get_webdriver_manager`` 會啟動瀏覽器並回傳管理器。管理器記住你啟動的每一個瀏覽器。

.. code-block:: python

    from je_web_runner import get_webdriver_manager

    manager = get_webdriver_manager("chrome", options=["--headless=new"])
    manager.webdriver_wrapper.to_url("https://example.com")
    manager.quit()

在動作檔中，使用 ``WR_new_driver`` 與 ``WR_quit_all``。

一個行程只有一個管理器。每次呼叫 ``get_webdriver_manager`` 都會啟動另一個瀏覽器，並回傳同一個管理器。

多個瀏覽器
----------

.. code-block:: python

    manager = get_webdriver_manager("chrome")     # 索引 0
    manager.new_driver("firefox")                 # 索引 1，成為目前的瀏覽器

    manager.change_webdriver(0)
    manager.webdriver_wrapper.to_url("https://example.com")

    manager.change_webdriver(1)
    manager.webdriver_wrapper.to_url("https://example.org")

    manager.quit()

包裝器一律操作目前的瀏覽器。切換瀏覽器不會改變目前元素，所以切換後請重新尋找元素。

方法
----

.. list-table::
   :header-rows: 1
   :widths: 34 26 40

   * - 方法
     - 指令
     - 用途
   * - ``new_driver(webdriver_name, options=None, **kwargs)``
     - ``WR_new_driver``
     - 啟動瀏覽器並設為目前的瀏覽器
   * - ``change_webdriver(index_of_webdriver)``
     - ``WR_change_index_of_webdriver``
     - 切換到另一個瀏覽器
   * - ``close_current_webdriver()``
     -
     - 結束目前的瀏覽器並忘記它。之後請用 ``change_webdriver`` 選擇另一個。
   * - ``close_choose_webdriver(webdriver_index)``
     -
     - 對指定索引的瀏覽器做同樣的事，其後的索引會減一。
   * - ``webdriver_wrapper.quit()``
     - ``WR_quit_current``
     - 結束目前的瀏覽器，並清除已存的測試物件。其他瀏覽器的索引不變。
   * - ``quit()``
     - ``WR_quit_all``
     - 結束所有瀏覽器，並清除已存的測試物件

``new_driver`` 接受 ``set_driver`` 的引數，例如 ``experimental_options`` 與 ``enable_bidi``
（:doc:`../webdriver_options/webdriver_options_doc`）。

.. list-table::
   :header-rows: 1
   :widths: 34 66

   * - 屬性
     - 內容
   * - ``webdriver_wrapper``
     - :doc:`WebDriver 包裝器 <../webdriver_wrapper/webdriver_wrapper_doc>`
   * - ``webdriver_element``
     - :doc:`元素包裝器 <../web_element/web_element_doc>`
   * - ``current_webdriver``
     - Selenium driver 本身，或 ``None``
