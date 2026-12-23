測試物件與已存名稱
==================

``TestObject`` 保存尋找元素的方式：一個值與一種策略。

.. code-block:: python

    from je_web_runner import TestObject, create_test_object, webdriver_wrapper_instance

    login = TestObject("#login", "css selector")
    webdriver_wrapper_instance.find_element(login)

    # 相同的物件，但引數順序相反
    login = create_test_object("css selector", "#login")

.. list-table::
   :header-rows: 1
   :widths: 30 34 36

   * - 策略
     - 大寫名稱
     - 值的範例
   * - ``css selector``
     - ``CSS_SELECTOR``
     - ``form button.primary``
   * - ``id``
     - ``ID``
     - ``user``
   * - ``name``
     - ``NAME``
     - ``q``
   * - ``xpath``
     - ``XPATH``
     - ``//button[text()='Buy']``
   * - ``class name``
     - ``CLASS_NAME``
     - ``primary``
   * - ``tag name``
     - ``TAG_NAME``
     - ``h1``
   * - ``link text``
     - ``LINK_TEXT``
     - ``Read more``
   * - ``partial link text``
     - ``PARTIAL_LINK_TEXT``
     - ``Read``

兩種寫法在任何地方都可以使用，其他策略會拋出 ``TypeError``。``get_test_object_type_list()`` 會回傳所有名稱。

.. note::

   在 0.0.99 與更早的版本中，Selenium 上只有小寫的 ``id``、``name`` 與 ``xpath`` 有效。請改用 ``find_element_by(selector, by="css selector")``。

已存名稱
--------

為定位器命名一次，之後在動作中使用這個名稱：

.. code-block:: json

    [
      ["WR_save_locator", {"name": "login_button", "value": "#login"}],
      ["WR_find_recorded_element", {"element_name": "login_button"}],
      ["WR_element_click"]
    ]

``WR_save_locator`` 接受 ``by``，預設為 CSS 選擇器。要把所有名稱放在同一個檔案，請使用 ``WR_load_locators`` 或 ``--locators``
（:doc:`../action_executor/action_executor_doc`）。

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - 指令
     - 用途
   * - ``WR_save_locator``
     - 以自選的名稱保存定位器
   * - ``WR_save_test_object``
     - 以定位器本身的值為名稱保存：``{"test_object_name": "q", "object_type": "name"}``
   * - ``WR_find_recorded_element``、``WR_find_recorded_elements``
     - 以已存名稱尋找
   * - ``WR_clear_test_objects``
     - 清除所有名稱。``WR_quit_all`` 也會清除。

在 Python 中，``save_locator(name, value, by)`` 位於 ``je_web_runner.utils.test_object.locator_file``，已存名稱的表格則是 ``test_object_record``：

.. code-block:: python

    from je_web_runner.utils.test_object.test_object_record.test_object_record_class import test_object_record

    test_object_record.save_test_object("q", "name")
    test_object_record.remove_test_object("q")
    test_object_record.clean_record()
