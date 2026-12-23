"""Action lists written as the keyword JSON files of a generated project."""

template_keyword_1: list = [
    ["WR_new_driver", {"webdriver_name": "firefox"}],
    ["WR_sleep", {"seconds": 1}],
    ["WR_minimize_window"],
    ["WR_sleep", {"seconds": 1}],
    ["WR_maximize_window"],
    ["WR_quit_all"]
]

template_keyword_2: list = [
    ["WR_new_driver", {"webdriver_name": "firefox"}],
    ["WR_maximize_window"],
    ["WR_to_url", {"url": "https://www.google.com"}],
    ["WR_save_test_object", {"test_object_name": "q", "object_type": "name"}],
    ["WR_find_recorded_element", {"element_name": "q"}],
    ["WR_element_click"],
    ["WR_element_input", {"input_value": "test 123 test"}],
    ["WR_sleep", {"seconds": 3}],
    ["WR_quit_all"]
]

bad_template_1 = [
    ["WR_set_record_enable", [True]],
    ["WR_add_package_to_executor", ["os"]],
    ["os_system", ["python --version"]],
    ["os_system", ["python -m pip --version"]],
]
