import sys
import traceback
from sys import stderr

from je_web_runner import TestObject
from je_web_runner import webdriver_wrapper_instance

try:
    webdriver_wrapper_instance.set_driver("firefox")
except Exception as error:  # pylint: disable=broad-except
    print(f"switch_test skipped: cannot start firefox ({error!r})", file=stderr)
    sys.exit(0)

try:
    firefox_webdriver = webdriver_wrapper_instance.current_webdriver
    webdriver_wrapper_instance.to_url("https://www.python.org")
    search_input = TestObject("q", "name")
    webdriver_wrapper_instance.implicitly_wait(3)
    webdriver_wrapper_instance.find_element(search_input)
    webdriver_wrapper_instance.switch("active_element")
    webdriver_wrapper_instance.switch("parent_frame")
    webdriver_wrapper_instance.switch("default_content")
    webdriver_wrapper_instance.quit()
except Exception:  # pylint: disable=broad-except
    traceback.print_exc()
    sys.exit(1)
