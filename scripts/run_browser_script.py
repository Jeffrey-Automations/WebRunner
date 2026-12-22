"""Run one browser script of the integration tests and keep geckodriver's trace of every Firefox it starts.

About once in a thousand starts Firefox loses its first window and every later command fails with "Browsing
context has been discarded". The scripts print the name of the error only, and it has not come up outside the
CI, so a script that fails prints the trace around that moment. A Firefox that does not start fails the run
as well: the scripts call that a skip, for people without Firefox, but the CI installs one.

Usage: ``python scripts/run_browser_script.py test/unit_test/cookie_test/cookie_test.py``
"""
from __future__ import annotations

import contextlib
import itertools
import runpy
import sys
import tempfile
import traceback
from pathlib import Path
from typing import Any, Iterator
from unittest import mock

from selenium.webdriver.firefox import service as firefox_service
from selenium.webdriver.firefox import webdriver as firefox_webdriver

TESTS = Path(__file__).resolve().parents[1] / "test"
LOST = ("no such window", "has been discarded")
BEFORE, AFTER, TAIL, WIDTH = 300, 40, 150, 500


@contextlib.contextmanager
def trace_firefox(folder: Path) -> Iterator[list[str]]:
    """Give every geckodriver a trace file in ``folder``; the list fills with the starts that failed."""
    start_service, start_browser = firefox_service.Service.__init__, firefox_webdriver.WebDriver.__init__
    numbers = itertools.count(1)
    failed: list[str] = []

    def service(self: Any, *args: Any, **options: Any) -> None:
        options["service_args"] = [*(options.get("service_args") or []), "--log", "trace"]
        options["log_output"] = str(folder / f"{next(numbers):03}.log")
        start_service(self, *args, **options)

    def browser(self: Any, *args: Any, **options: Any) -> None:
        try:
            start_browser(self, *args, **options)
        except Exception as error:
            failed.append(f"{type(error).__name__}: {error}")
            raise

    with (mock.patch.object(firefox_service.Service, "__init__", service),
          mock.patch.object(firefox_webdriver.WebDriver, "__init__", browser)):
        yield failed


def excerpt(folder: Path) -> list[str]:
    """The trace around the first lost window, or the end of the last trace when no window was lost."""
    title, lines = "no Firefox was started", []
    for path in sorted(folder.glob("*.log")):
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        title = f"end of the trace of Firefox {path.stem}"
        lost = next((i for i, line in enumerate(lines) if any(sign in line.lower() for sign in LOST)), None)
        if lost is not None:
            title = f"Firefox {path.stem} lost its window at line {lost + 1} of {len(lines)}"
            lines = lines[max(0, lost - BEFORE):lost + AFTER]
            break
    else:
        lines = lines[-TAIL:]
    return [f"---- {title}", *(line[:WIDTH] for line in lines), "---- end"]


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
    except Exception:  # pylint: disable=broad-except  # whatever it is, the trace belongs with it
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
        with trace_firefox(Path(name)) as failed:
            code = run(script)
        for reason in failed:
            print(f"Firefox did not start: {reason}", file=sys.stderr)
        code = code or int(bool(failed))
        if code:
            print("\n".join(excerpt(Path(name))), file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
