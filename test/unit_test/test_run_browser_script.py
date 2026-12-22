"""The CI helper that runs one browser script and writes down what is left when Firefox loses its window."""
import importlib.util
from pathlib import Path

import pytest
from selenium.common.exceptions import NoSuchWindowException
from selenium.webdriver.firefox import service as firefox_service
from selenium.webdriver.firefox import webdriver as firefox_webdriver

ROOT = Path(__file__).resolve().parents[2]
_SPEC = importlib.util.spec_from_file_location("run_browser_script", ROOT / "scripts" / "run_browser_script.py")
helper = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(helper)


@pytest.fixture
def run(tmp_path, monkeypatch, capsys):
    """Run a script with this text; answer its exit code and what it left on stderr."""
    monkeypatch.setattr(helper, "TESTS", tmp_path)
    monkeypatch.setattr(helper.sys, "argv", list(helper.sys.argv))
    monkeypatch.setattr(helper.sys, "path", list(helper.sys.path))

    def start(text):
        script = tmp_path / "script.py"
        script.write_text(text, encoding="utf-8")
        return helper.main([str(script)]), capsys.readouterr().err

    return start


@pytest.mark.parametrize(("text", "code"), [
    ("", 0), ("import sys; sys.exit()", 0), ("import sys; sys.exit(3)", 3), ("import sys; sys.exit('no')", 1),
    ("raise ValueError('odd')", 1), ("import sys; assert sys.argv == [__file__] and __name__ == '__main__'", 0)])
def test_the_exit_code_is_the_one_of_the_script(run, text, code):
    answer, errors = run(text)
    assert answer == code
    assert ("no Firefox was started" in errors) == bool(code)


@pytest.mark.parametrize("asked", ["", "1"])
def test_every_firefox_is_logged_and_selenium_is_left_as_it_was(run, monkeypatch, asked):
    monkeypatch.setenv("FIREFOX_TRACE", asked)
    before = firefox_service.Service.__init__, firefox_webdriver.WebDriver.__init__, firefox_webdriver.WebDriver.execute
    code, errors = run(f'''
from selenium.webdriver.firefox.service import Service
for number in (1, 2):
    service = Service(executable_path="geckodriver", service_args=["--port", "1"])
    assert service.service_args[:2] == ["--port", "1"], service.service_args
    assert ("--log trace" in " ".join(service.service_args)) is {asked == "1"}, service.service_args
    service.log_output.write("start " + str(number))
    service.log_output.close()
raise SystemExit(1)
''')
    assert code == 1
    assert "end of the log of Firefox 002" in errors
    assert "start 2" in errors
    assert "start 1" not in errors
    assert firefox_service.Service.__init__ is before[0]
    assert firefox_webdriver.WebDriver.__init__ is before[1]
    assert firefox_webdriver.WebDriver.execute is before[2]


def test_a_firefox_that_does_not_start_is_no_skip_here(run):
    code, errors = run('''
import sys
from selenium import webdriver
from selenium.webdriver.firefox.service import Service
try:
    webdriver.Firefox(service=Service(executable_path="no-such-geckodriver"))
except Exception:
    sys.exit(0)
''')
    assert code == 1
    assert "Firefox did not start: " in errors


def test_a_lost_window_is_shown_with_what_came_before_it(tmp_path):
    lines = [f"line {number}" for number in range(1000)]
    lines[700] = '{"error":"no such window","message":"Browsing context has been discarded"}' + "x" * 900
    (tmp_path / "001.log").write_text("\n".join(lines), encoding="utf-8")
    (tmp_path / "002.log").write_text("a later start", encoding="utf-8")
    shown = helper.excerpt(tmp_path)
    assert shown[0] == "---- Firefox 001 lost its window at line 701 of 1000"
    assert shown[1] == "line 400"
    assert shown[-2] == "line 739"


def test_the_first_lost_window_is_looked_into_once_and_still_raised(run, monkeypatch):
    asked = []

    def execute(_self, command, _parameters=None):
        asked.append(command)
        if command == "get":
            raise NoSuchWindowException("Browsing context has been discarded")
        return {"value": f"answer to {command}"}

    monkeypatch.setattr(firefox_webdriver.WebDriver, "__init__",
                        lambda self: vars(self).update(caps={"browserVersion": "1"}))
    monkeypatch.setattr(firefox_webdriver.WebDriver, "execute", execute)
    monkeypatch.setattr(helper, "processes", lambda: ["12:00 4 2 firefox.exe " + "x" * 900])
    monkeypatch.setattr(helper.time, "sleep", asked.append)
    code, errors = run('''
from selenium import webdriver
from selenium.common.exceptions import NoSuchWindowException
browser = webdriver.Firefox()
for _ in range(2):
    try:
        browser.execute("get", {"url": "about:blank"})
    except NoSuchWindowException as error:
        print("raised", error.msg)
raise SystemExit(1)
''')
    handles, tab = helper.Command.W3C_GET_WINDOW_HANDLES, helper.Command.NEW_WINDOW
    assert code == 1
    assert asked == ["get", handles, 2, handles, tab, handles, "get"]
    assert "get found no window 0.0" in errors
    assert "'browserVersion': '1'" in errors
    assert f"windows 2 s later: 'answer to {handles}'" in errors
    assert max(map(len, errors.splitlines())) == helper.WIDTH


def test_only_scripts_of_the_tests_are_run(tmp_path, capsys):
    outside = tmp_path / "script.py"
    outside.write_text("raise SystemExit(0)", encoding="utf-8")
    for arguments in ([], [str(outside)], [str(ROOT / "test" / "missing.py")]):
        assert helper.main(arguments) == 2
    assert "usage" in capsys.readouterr().err


@pytest.mark.parametrize("name", ["test_dev.yml", "test_stable.yml"])
def test_the_ci_sends_every_firefox_script_through_it(name):
    text = (ROOT / ".github" / "workflows" / name).read_text(encoding="utf-8")
    direct = [line.split()[-1] for line in text.splitlines() if "run: python ./test/" in line]
    scripts = {path: (ROOT / path).read_text(encoding="utf-8").lower() for path in direct}
    starts = ("set_driver(", "get_webdriver_manager", "new_driver(")
    assert scripts
    missed = [path for path, code in scripts.items() if "firefox" in code and any(sign in code for sign in starts)]
    assert missed == []
