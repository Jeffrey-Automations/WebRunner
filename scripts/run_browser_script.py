"""Run one browser script of the integration tests and write down what is left when Firefox loses its window.

About once in 1300 starts Firefox loses its only window and every later command fails with "Browsing context
has been discarded". The scripts print the name of the error only, and it has not come up outside the CI. So
the first time it happens this asks Firefox what is still there, and a script that fails prints that together
with geckodriver's log. A Firefox that does not start fails the run as well: the scripts call that a skip, for
people without Firefox, but the CI installs one.

Usage: ``python scripts/run_browser_script.py test/unit_test/cookie_test/cookie_test.py``

``FIREFOX_TRACE=1`` makes geckodriver log every message. That slows Firefox down and may hide the loss, so only
some jobs of the CI set it.
"""
from __future__ import annotations

import contextlib
import itertools
import os
import runpy
import subprocess  # nosec B404  # reason: one fixed command, see PROCESSES
import sys
import tempfile
import time
import traceback
from pathlib import Path
from typing import Any, Iterator
from unittest import mock

from selenium.common.exceptions import NoSuchWindowException, WebDriverException
from selenium.webdriver.firefox import service as firefox_service
from selenium.webdriver.firefox import webdriver as firefox_webdriver
from selenium.webdriver.remote.command import Command

TESTS = Path(__file__).resolve().parents[1] / "test"
LOST = ("no such window", "has been discarded")
BEFORE, AFTER, TAIL, WIDTH = 300, 40, 150, 500
PROCESSES = ("powershell", "-NoProfile", "-Command",
             "Get-CimInstance Win32_Process -Filter \"name='firefox.exe' or name='geckodriver.exe'\" | "
             "ForEach-Object { \"$($_.CreationDate.ToString('HH:mm:ss.fff')) $($_.ProcessId) "
             "$($_.ParentProcessId) $($_.CommandLine)\" }")


def processes() -> list[str]:
    """Every Firefox and geckodriver that runs, with its start time, id, parent and command line."""
    try:
        done = subprocess.run(PROCESSES, capture_output=True, text=True, timeout=60, check=False)  # nosec B603
    except (OSError, subprocess.SubprocessError) as error:
        return [f"processes not listed: {error!r}"]
    return done.stdout.splitlines()


def what_is_left(browser: Any, execute: Any, command: str, age: float) -> list[str]:
    """What ``browser`` still answers after ``command`` found no window; the session stays where it is."""
    def ask(name: str, **parameters: Any) -> str:
        try:
            return repr(execute(browser, name, parameters)["value"])
        except WebDriverException as error:
            return f"{type(error).__name__}: {error.msg}"

    names = ("browserVersion", "moz:geckodriverVersion", "moz:processID")
    known = {name: browser.capabilities.get(name) for name in names}
    left = [f"{command} found no window {age:.2f} s after the start; {known}",
            f"windows: {ask(Command.W3C_GET_WINDOW_HANDLES)}"]
    time.sleep(2)
    return [*left, f"windows 2 s later: {ask(Command.W3C_GET_WINDOW_HANDLES)}",
            f"a new tab: {ask(Command.NEW_WINDOW, type='tab')}",
            f"windows after that: {ask(Command.W3C_GET_WINDOW_HANDLES)}", *processes()]


@contextlib.contextmanager
def watch_firefox(folder: Path) -> Iterator[tuple[list[str], list[str]]]:
    """Log every geckodriver to ``folder``; the lists fill with the failed starts and with the first loss."""
    service = firefox_service.Service.__init__
    browser, execute = firefox_webdriver.WebDriver.__init__, firefox_webdriver.WebDriver.execute
    numbers, started = itertools.count(1), {}
    failed: list[str] = []
    left: list[str] = []

    def log(self: Any, *args: Any, **options: Any) -> None:
        if os.environ.get("FIREFOX_TRACE") == "1":
            options["service_args"] = [*(options.get("service_args") or []), "--log", "trace"]
        options["log_output"] = str(folder / f"{next(numbers):03}.log")
        service(self, *args, **options)

    def start(self: Any, *args: Any, **options: Any) -> None:
        try:
            browser(self, *args, **options)
        except Exception as error:
            failed.append(f"{type(error).__name__}: {error}")
            raise
        started[id(self)] = time.monotonic()

    def run_command(self: Any, driver_command: str, params: Any = None) -> Any:
        try:
            return execute(self, driver_command, params)
        except NoSuchWindowException:
            if not left:
                age = time.monotonic() - started.get(id(self), time.monotonic())
                left.extend(what_is_left(self, execute, driver_command, age))
            raise

    with (mock.patch.object(firefox_service.Service, "__init__", log),
          mock.patch.object(firefox_webdriver.WebDriver, "__init__", start),
          mock.patch.object(firefox_webdriver.WebDriver, "execute", run_command)):
        yield failed, left


def excerpt(folder: Path) -> list[str]:
    """The log around the first lost window, or the end of the last log when none of them names a loss."""
    title, lines = "no Firefox was started", []
    for path in sorted(folder.glob("*.log")):
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        title = f"end of the log of Firefox {path.stem}"
        lost = next((i for i, line in enumerate(lines) if any(sign in line.lower() for sign in LOST)), None)
        if lost is not None:
            title = f"Firefox {path.stem} lost its window at line {lost + 1} of {len(lines)}"
            lines = lines[max(0, lost - BEFORE):lost + AFTER]
            break
    else:
        lines = lines[-TAIL:]
    return [f"---- {title}", *lines, "---- end"]


def run(script: Path) -> int:
    """Run ``script`` as ``python script`` would and return its exit code."""
    sys.argv, sys.path[0] = [str(script)], str(script.parent)
    try:
        runpy.run_path(str(script), run_name="__main__")
    except SystemExit as stop:
        if stop.code is None or isinstance(stop.code, int):
            return stop.code or 0
        print(stop.code, file=sys.stderr)
        return 1
    except Exception:  # pylint: disable=broad-except  # whatever it is, the log belongs with it
        traceback.print_exc()
        return 1
    return 0


def main(arguments: list[str]) -> int:
    """Check the one argument, run that script and explain a failure."""
    script = Path(arguments[0]).resolve() if len(arguments) == 1 else None
    if script is None or not script.is_file() or not script.is_relative_to(TESTS):
        print("usage: run_browser_script.py <a script below test/>", file=sys.stderr)
        return 2
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as name:
        with watch_firefox(Path(name)) as (failed, left):
            code = run(script)
        code = code or int(bool(failed))
        if code:
            told = [*(f"Firefox did not start: {reason}" for reason in failed), *left, *excerpt(Path(name))]
            print("\n".join(line[:WIDTH] for line in told), file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
