"""
Lighthouse 跑分器：呼叫官方 ``lighthouse`` Node CLI，回傳分數摘要。
Lighthouse runner. Shells out to the official ``lighthouse`` Node CLI and
parses the JSON output to ``{performance, accessibility, best_practices,
seo, pwa}`` scores (all 0–1).

需要環境內已安裝 ``lighthouse`` (npm install -g lighthouse)。
Requires the lighthouse CLI on PATH (``npm install -g lighthouse``).
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess  # nosec B404 — controlled args, no shell
import tempfile
from pathlib import Path
from typing import Any

from je_web_runner.utils.exception.exceptions import WebRunnerException
from je_web_runner.utils.logging.loggin_instance import web_runner_logger


class LighthouseError(WebRunnerException):
    """Raised when the Lighthouse run fails or its output cannot be parsed."""


_DEFAULT_TIMEOUT = 180
_PROGRAM_NAMES = frozenset({"lighthouse", "lighthouse.cmd", "lighthouse.exe"})
_BATCH_SUFFIXES = frozenset({".cmd", ".bat"})
# Options that make Lighthouse load code or a settings file, or that this module sets itself.
_REFUSED_ARG_RE = re.compile(
    r"--(?:no-)?(?:config-path|cli-flags-path|plugins|precomputed-lantern-data-path|chrome-flags|output|output-path)"
    r"(?:=|\Z)", re.IGNORECASE)
# Chrome switches whose value is a program that Chrome starts.
_PROGRAM_FLAG_RE = re.compile(
    r"--(?:[a-z0-9-]+-cmd-prefix|gpu-launcher|browser-subprocess-path)(?:=|\Z)", re.IGNORECASE)


def _check_url(url: str) -> str:
    if not isinstance(url, str) or not url.startswith(("http://", "https://")):  # NOSONAR — scheme allow-list
        raise LighthouseError(f"URL must be http(s): {url!r}")
    return url


def _launcher(lighthouse_path: str) -> list[str]:
    """
    啟動 Lighthouse CLI 的 argv 開頭
    What starts the Lighthouse CLI at ``lighthouse_path``, a path or a name looked up on ``PATH``.

    Only a file called ``lighthouse`` is accepted, so an action file cannot name another program. On
    Windows npm installs a batch file, which ``subprocess`` does not find by its plain name and which would
    hand the URL to ``cmd.exe``; the script behind it is run with ``node`` instead.
    """
    if not isinstance(lighthouse_path, str) or re.split(r"[\\/]", lighthouse_path)[-1].lower() not in _PROGRAM_NAMES:
        raise LighthouseError(f"lighthouse_path must name the lighthouse CLI, got {lighthouse_path!r}")
    found = shutil.which(lighthouse_path)
    if found is None or Path(found).suffix.lower() not in _BATCH_SUFFIXES:
        return [lighthouse_path]
    folder = Path(found).resolve().parent
    node = shutil.which("node")
    # A global install keeps node_modules beside the batch file; a project's is in node_modules/.bin.
    for modules in (folder / "node_modules", folder.parent):
        script = modules / "lighthouse" / "cli" / "index.js"
        if node is not None and script.is_file():
            return [node, str(script)]
    raise LighthouseError(f"cannot start {found!r}: node or the lighthouse package behind it was not found")


def _checked_args(name: str, values: list[str] | None, refused: re.Pattern[str]) -> list[str]:
    """``values`` when each is a ``--option`` that ``refused`` does not match."""
    for value in values or []:
        if not isinstance(value, str) or not value.startswith("--") or refused.match(value):
            raise LighthouseError(f"{name} does not accept {value!r}")
    return list(values or [])


def _build_command(
    url: str,
    output_path: str,
    lighthouse_path: str,
    chrome_flags: list[str] | None,
    extra_args: list[str] | None,
) -> list[str]:
    cmd: list[str] = [
        *_launcher(lighthouse_path),
        url,
        "--output=json",
        f"--output-path={output_path}",
        "--quiet",
        "--no-enable-error-reporting",
    ]
    flags = _checked_args("chrome_flags", chrome_flags, _PROGRAM_FLAG_RE)
    if flags:
        cmd.append(f"--chrome-flags={' '.join(flags)}")
    return cmd + _checked_args("extra_args", extra_args, _REFUSED_ARG_RE)


def _summarise(report: dict[str, Any]) -> dict[str, Any]:
    categories = report.get("categories") or {}

    def _score(key: str) -> float | None:
        bucket = categories.get(key)
        if isinstance(bucket, dict):
            score = bucket.get("score")
            return float(score) if isinstance(score, (int, float)) else None
        return None

    return {
        "performance": _score("performance"),
        "accessibility": _score("accessibility"),
        "best_practices": _score("best-practices"),
        "seo": _score("seo"),
        "pwa": _score("pwa"),
    }


def _report_target(output_path: str | None) -> str:
    """Where the lighthouse CLI writes its JSON: ``output_path``, or a fresh temporary file."""
    if output_path is not None:
        return output_path
    # ``NamedTemporaryFile`` returns a securely-generated path without
    # the ``mktemp`` race; ``delete=False`` lets the lighthouse CLI
    # write to it before we read it back, and we clean up at the end.
    with tempfile.NamedTemporaryFile(suffix=".lh.json", delete=False) as tmp:
        return tmp.name


def run_lighthouse(
    url: str,
    output_path: str | None = None,
    lighthouse_path: str = "lighthouse",
    chrome_flags: list[str] | None = None,
    extra_args: list[str] | None = None,
    timeout: int = _DEFAULT_TIMEOUT,
) -> dict[str, Any]:
    """
    執行 Lighthouse 並回傳 ``{scores, report_path, raw}``
    Run Lighthouse against ``url`` and return scores plus the raw report.

    :param output_path: 報告 JSON 的儲存位置；None 時用暫存檔
    :param lighthouse_path: ``lighthouse`` 可執行檔路徑（預設依賴 PATH）；檔名必須是 lighthouse
        path of the CLI (looked up on ``PATH`` by default); the file must be called ``lighthouse``
    :param chrome_flags: 透過 ``--chrome-flags`` 帶給 headless Chrome 的旗標
        flags for Chrome; those that name a program to start are refused
    :param extra_args: 直接附加到命令列尾的自訂參數
        more ``--options`` for the CLI; those that load a config, a plugin or a settings file are refused
    """
    safe_url = _check_url(url)
    web_runner_logger.info(f"run_lighthouse: {safe_url}")
    using_tmp = output_path is None
    target = _report_target(output_path)
    cmd = _build_command(safe_url, target, lighthouse_path, chrome_flags, extra_args)
    try:
        # cmd is built from a static argv list, never user shell input.
        # nosemgrep: python.lang.security.audit.dangerous-subprocess-use-audit.dangerous-subprocess-use-audit
        result = subprocess.run(  # nosec B603 — explicit list, shell=False
            cmd,
            timeout=timeout,
            check=False,
            capture_output=True,
            text=True,
        )
    except FileNotFoundError as error:
        raise LighthouseError(
            f"lighthouse CLI not found at {lighthouse_path!r}; install via npm"
        ) from error
    except subprocess.TimeoutExpired as error:
        raise LighthouseError(f"lighthouse timed out after {timeout}s") from error
    if result.returncode != 0:
        raise LighthouseError(
            f"lighthouse exited with {result.returncode}: {result.stderr.strip()[:200]}"
        )
    try:
        raw = json.loads(Path(target).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise LighthouseError(f"failed to read lighthouse report: {error}") from error
    summary = {
        "scores": _summarise(raw),
        "report_path": None if using_tmp else target,
        "raw": raw,
    }
    if using_tmp:
        try:
            Path(target).unlink()
        except OSError:
            pass
    return summary


def assert_scores(result: dict[str, Any], thresholds: dict[str, float]) -> None:
    """
    斷言所有指定分數皆達門檻
    Assert each requested category score is at or above its threshold (0–1).
    """
    scores = result.get("scores") if isinstance(result, dict) else None
    if not isinstance(scores, dict):
        raise LighthouseError("lighthouse result missing 'scores' dict")
    breaches: list[dict[str, Any]] = []
    for category, minimum in thresholds.items():
        value = scores.get(category)
        if value is None:
            breaches.append({"category": category, "value": None, "min": minimum})
            continue
        if value < minimum:
            breaches.append({"category": category, "value": value, "min": minimum})
    if breaches:
        raise LighthouseError(f"lighthouse scores below threshold: {breaches}")
