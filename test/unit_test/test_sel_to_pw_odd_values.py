"""Whatever an argument holds, a translation says why it refuses it; it neither crashes nor guesses."""
import inspect
import json
import unittest

from test_sel_to_pw_backend import SAMPLES

from je_web_runner.utils.executor.action_executor import executor
from je_web_runner.utils.sel_to_pw import BackendTranslationError, translatable_commands, translate_for_backend
from je_web_runner.utils.sel_to_pw.backend_rules import QUEUED_COMMANDS

_PLACEHOLDER = "${value}"
_ODD = (_PLACEHOLDER, [_PLACEHOLDER], {"a": _PLACEHOLDER}, 7, -1.5, None, True, "", [], [3], {"a": 1})
# Valid arguments for the Playwright commands with a required parameter that takes more than any text.
_PLAYWRIGHT_SAMPLES = {
    "WR_pw_connect_over_cdp": {"endpoint_url": "http://127.0.0.1:9222"},
    "WR_pw_wait_for_url": {"url": "**/home**"},
    "WR_pw_wait_for_timeout": {"timeout_ms": 5},
    "WR_pw_clock_set_time": {"time_ms": 5},
    "WR_pw_add_cookies": {"cookies": [{"name": "a", "value": "b", "domain": "c.test"}]},
    "WR_pw_element_select_option": {"index": 1, "keep_selected": True},
    "WR_pw_element_press": {"key": "Enter"},
    "WR_pw_keyboard_press": {"key": "Enter"},
}
# Selenium downloads its driver and opens its BiDi channel; Playwright does neither, so these are left out.
_LEFT_OUT = {"install_driver", "webdriver_manager_option_dict", "enable_bidi"}
_NAMED = (inspect.Parameter.POSITIONAL_OR_KEYWORD, inspect.Parameter.KEYWORD_ONLY)


def _actions(command, name, value, parameters):
    """``command`` with valid arguments except ``name``, in a list that also runs what it queues."""
    given = SAMPLES.get(command) or _PLAYWRIGHT_SAMPLES.get(command) or {
        parameter.name: "a" for parameter in parameters if parameter.default is parameter.empty}
    return [[command, {**given, name: value}], *([["WR_perform"]] if command in QUEUED_COMMANDS else [])]


class TestOddValues(unittest.TestCase):

    def _check(self, backend, command):
        parameters = [parameter for parameter in inspect.signature(executor.event_dict[command]).parameters.values()
                      if parameter.kind in _NAMED]
        for name in (parameter.name for parameter in parameters):
            for value in _ODD:
                with self.subTest(command=command, name=name, value=value):
                    try:
                        translated = translate_for_backend(_actions(command, name, value, parameters), backend)
                    except BackendTranslationError as refusal:
                        self.assertTrue(refusal.problems[0].reason)
                        continue
                    if _PLACEHOLDER in json.dumps(value) and name not in _LEFT_OUT:
                        self.assertIn(_PLACEHOLDER, json.dumps(translated, default=str))

    def test_every_argument_of_every_translatable_command(self):
        for backend in ("playwright", "selenium"):
            commands = translatable_commands(backend)
            self.assertGreater(len(commands), 100)
            for command in commands:
                self._check(backend, command)


if __name__ == "__main__":
    unittest.main()
