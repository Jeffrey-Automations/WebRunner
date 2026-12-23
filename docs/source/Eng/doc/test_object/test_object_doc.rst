Test objects and saved names
============================

A ``TestObject`` holds how to find an element: a value and a strategy.

.. code-block:: python

    from je_web_runner import TestObject, create_test_object, webdriver_wrapper_instance

    login = TestObject("#login", "css selector")
    webdriver_wrapper_instance.find_element(login)

    # the same with the arguments the other way round
    login = create_test_object("css selector", "#login")

.. list-table::
   :header-rows: 1
   :widths: 30 34 36

   * - Strategy
     - Name in capitals
     - Example value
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

Both spellings work everywhere. Another strategy raises ``TypeError``. ``get_test_object_type_list()`` returns the names.

.. note::

   In 0.0.99 and earlier, only ``id``, ``name`` and ``xpath`` in lower case worked on Selenium. Use
   ``find_element_by(selector, by="css selector")`` there.

Saved names
-----------

Give a locator a name once, and use the name in the actions:

.. code-block:: json

    [
      ["WR_save_locator", {"name": "login_button", "value": "#login"}],
      ["WR_find_recorded_element", {"element_name": "login_button"}],
      ["WR_element_click"]
    ]

``WR_save_locator`` takes ``by``, which is a CSS selector by default. To keep all names in one file, use
``WR_load_locators`` or ``--locators`` (:doc:`../action_executor/action_executor_doc`).

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Command
     - Use
   * - ``WR_save_locator``
     - Save a locator under a name of your choice
   * - ``WR_save_test_object``
     - Save a locator under its own value: ``{"test_object_name": "q", "object_type": "name"}``
   * - ``WR_find_recorded_element``, ``WR_find_recorded_elements``
     - Find by the saved name
   * - ``WR_clear_test_objects``
     - Forget all names. ``WR_quit_all`` does this too.

From Python, ``save_locator(name, value, by)`` is in ``je_web_runner.utils.test_object.locator_file``, and the table of
saved names is ``test_object_record``:

.. code-block:: python

    from je_web_runner.utils.test_object.test_object_record.test_object_record_class import test_object_record

    test_object_record.save_test_object("q", "name")
    test_object_record.remove_test_object("q")
    test_object_record.clean_record()
