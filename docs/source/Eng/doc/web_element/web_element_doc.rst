Element wrapper
===============

``web_element_wrapper`` acts on the current element, which is the one the last search found.

.. code-block:: python

    from je_web_runner import web_element_wrapper, webdriver_wrapper_instance

    webdriver_wrapper_instance.find_element_by("#user")
    web_element_wrapper.input_to_element("alice")

    webdriver_wrapper_instance.find_element_by("button[type=submit]")
    web_element_wrapper.click_element()

In an action file:

.. code-block:: json

    [
      ["WR_find_element_by", {"selector": "#user"}],
      ["WR_element_input", {"input_value": "alice"}],
      ["WR_find_element_by", {"selector": "button[type=submit]"}],
      ["WR_element_click"]
    ]

After the page changes, an element may no longer exist. Find it again.

Methods
-------

.. list-table::
   :header-rows: 1
   :widths: 36 34 30

   * - Method
     - Command
     - Use
   * - ``click_element()``
     - ``WR_element_click``
     - Click
   * - ``input_to_element(input_value)``
     - ``WR_element_input``
     - Type after the text already there
   * - ``clear()``
     - ``WR_element_clear``
     - Empty a field
   * - ``submit()``
     - ``WR_element_submit``
     - Submit the form
   * - ``hover()``
     - ``WR_element_hover``
     - Move the mouse over it
   * - ``check()``, ``uncheck()``
     - ``WR_element_check``, ``WR_element_uncheck``
     - Set a checkbox. Nothing happens when it is already right.
   * - ``select_by_value(value)``
     - ``WR_element_select_by_value``
     - Choose an option
   * - ``select_by_visible_text(text)``
     - ``WR_element_select_by_visible_text``
     - Choose an option by its text
   * - ``select_by_index(index)``
     - ``WR_element_select_by_index``
     - Choose an option by position, from 0
   * - ``inner_text()``
     - ``WR_element_inner_text``
     - The visible text
   * - ``inner_html()``
     - ``WR_element_inner_html``
     - The HTML inside
   * - ``get_attribute(name)``
     - ``WR_element_get_attribute``
     - The property or attribute, as Selenium reads it
   * - ``get_property(name)``
     - ``WR_element_get_property``
     - The JavaScript property
   * - ``get_dom_attribute(name)``
     - ``WR_element_get_dom_attribute``
     - The attribute as written in the HTML
   * - ``value_of_css_property(property_name)``
     - ``WR_element_value_of_css_property``
     - A CSS value
   * - ``is_displayed()``
     - ``WR_element_is_displayed``
     - Whether it is visible
   * - ``is_enabled()``
     - ``WR_element_is_enabled``
     - Whether it can be used
   * - ``is_selected()``
     - ``WR_element_is_selected``
     - Whether it is checked or chosen
   * - ``screenshot(filename)``
     - ``WR_element_screenshot``
     - Save a picture. ``.png`` is added to the name.
   * - ``check_current_web_element(check_dict)``
     - ``WR_element_assert``
     - Compare with expected values (:doc:`../assertion/assertion_doc`)
   * - ``change_web_element(element_index)``
     - ``WR_element_change_web_element``
     - Choose another element of the last list
   * - ``get_select()``
     - ``WR_element_get_select``
     - Selenium's ``Select`` object

Several elements
----------------

``find_elements_by`` stores a list. Choose one by its position, starting at 0:

.. code-block:: python

    webdriver_wrapper_instance.find_elements_by("li.result")
    print(len(web_element_wrapper.current_web_element_list))
    web_element_wrapper.change_web_element(2)
    web_element_wrapper.click_element()

``current_web_element`` is the Selenium element itself, or ``None``.
