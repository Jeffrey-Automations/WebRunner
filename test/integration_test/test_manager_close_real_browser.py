"""Closing one of the manager's browsers ends its driver process, however many tabs it has open."""
import unittest

from selenium.common.exceptions import WebDriverException

from je_web_runner.manager.webrunner_manager import WebdriverManager

_CHROME = {"webdriver_name": "chrome", "options": ["--headless=new"], "install_driver": False}


class TestCloseOneBrowser(unittest.TestCase):

    def setUp(self):
        self.manager = WebdriverManager()
        self.addCleanup(self.manager.quit)
        try:
            for _ in range(2):
                self.manager.new_driver(**_CHROME)
        except WebDriverException as error:
            self.skipTest(f"Chrome is not available: {error!r}")
        self.first, self.second = self.manager._current_webdriver_list

    @staticmethod
    def _running(driver):
        return driver.service.process is not None and driver.service.process.poll() is None

    def test_neither_way_leaves_a_process(self):
        self.second.switch_to.new_window("tab")
        self.manager.close_current_webdriver()
        self.assertFalse(self._running(self.second))
        self.assertTrue(self._running(self.first))
        self.manager.close_choose_webdriver(0)
        self.assertFalse(self._running(self.first))


if __name__ == "__main__":
    unittest.main()
