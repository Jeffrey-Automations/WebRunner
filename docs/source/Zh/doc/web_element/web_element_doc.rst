元素包裝器
==========

``web_element_wrapper`` 操作目前元素，也就是最後一次尋找所得到的元素。

.. code-block:: python

    from je_web_runner import web_element_wrapper, webdriver_wrapper_instance

    webdriver_wrapper_instance.find_element_by("#user")
    web_element_wrapper.input_to_element("alice")

    webdriver_wrapper_instance.find_element_by("button[type=submit]")
    web_element_wrapper.click_element()

在動作檔中：

.. code-block:: json

    [
      ["WR_find_element_by", {"selector": "#user"}],
      ["WR_element_input", {"input_value": "alice"}],
      ["WR_find_element_by", {"selector": "button[type=submit]"}],
      ["WR_element_click"]
    ]

頁面改變後，元素可能已經不存在，請重新尋找。

方法
----

.. list-table::
   :header-rows: 1
   :widths: 36 34 30

   * - 方法
     - 指令
     - 用途
   * - ``click_element()``
     - ``WR_element_click``
     - 點擊
   * - ``input_to_element(input_value)``
     - ``WR_element_input``
     - 在現有文字之後輸入
   * - ``clear()``
     - ``WR_element_clear``
     - 清空欄位
   * - ``submit()``
     - ``WR_element_submit``
     - 送出表單
   * - ``hover()``
     - ``WR_element_hover``
     - 將滑鼠移到元素上
   * - ``check()``、``uncheck()``
     - ``WR_element_check``、``WR_element_uncheck``
     - 設定核取方塊。狀態已正確時不做任何事。
   * - ``select_by_value(value)``
     - ``WR_element_select_by_value``
     - 選擇選項
   * - ``select_by_visible_text(text)``
     - ``WR_element_select_by_visible_text``
     - 依文字選擇選項
   * - ``select_by_index(index)``
     - ``WR_element_select_by_index``
     - 依位置選擇選項，從 0 起算
   * - ``inner_text()``
     - ``WR_element_inner_text``
     - 可見的文字
   * - ``inner_html()``
     - ``WR_element_inner_html``
     - 內部的 HTML
   * - ``get_attribute(name)``
     - ``WR_element_get_attribute``
     - Selenium 讀到的屬性或特性
   * - ``get_property(name)``
     - ``WR_element_get_property``
     - JavaScript 特性
   * - ``get_dom_attribute(name)``
     - ``WR_element_get_dom_attribute``
     - 寫在 HTML 中的屬性
   * - ``value_of_css_property(property_name)``
     - ``WR_element_value_of_css_property``
     - CSS 的值
   * - ``is_displayed()``
     - ``WR_element_is_displayed``
     - 是否可見
   * - ``is_enabled()``
     - ``WR_element_is_enabled``
     - 是否可用
   * - ``is_selected()``
     - ``WR_element_is_selected``
     - 是否已勾選或選取
   * - ``screenshot(filename)``
     - ``WR_element_screenshot``
     - 儲存圖片，檔名會加上 ``.png``。
   * - ``check_current_web_element(check_dict)``
     - ``WR_element_assert``
     - 與預期值比較（:doc:`../assertion/assertion_doc`）
   * - ``change_web_element(element_index)``
     - ``WR_element_change_web_element``
     - 從最後的清單選擇另一個元素
   * - ``get_select()``
     - ``WR_element_get_select``
     - Selenium 的 ``Select`` 物件

多個元素
--------

``find_elements_by`` 會保存一份清單。以位置選擇其中一個，從 0 起算：

.. code-block:: python

    webdriver_wrapper_instance.find_elements_by("li.result")
    print(len(web_element_wrapper.current_web_element_list))
    web_element_wrapper.change_web_element(2)
    web_element_wrapper.click_element()

``current_web_element`` 是 Selenium 元素本身，或 ``None``。
